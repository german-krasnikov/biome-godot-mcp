using System;
using System.Buffers.Binary;
using System.Net;
using System.Net.Sockets;
using System.Text;
using System.Threading;
using System.Threading.Tasks;
using Godot;

/// <summary>TcpListener accept loop and per-client message pump for the Biome MCP plugin.
/// WARNING: All awaits use ConfigureAwait(false) — code after any await runs on ThreadPool.
/// Godot API calls must go through Callable.From(() => ...).CallDeferred().</summary>
public class ConnectionHandler
{
    private const int MaxMessageSize = 10_000_000;

    private TcpListener? _listener;
    private CancellationTokenSource? _cts;
    private int _port;
    private volatile int _clientCount;

    public bool IsRunning => _listener != null && _cts != null && !_cts.IsCancellationRequested;
    public bool IsClientConnected => _clientCount > 0;
    public int Port => _port;

    public bool PortFallback { get; private set; }

    public void Start(int port)
    {
        _port = port;
        _cts = new CancellationTokenSource();

        // Retry on same port, then fallback to free port (mirrors Unity PortResolver)
        int maxAttempts = ProtocolConstants.MaxBindAttempts;
        int baseDelay = ProtocolConstants.BindRetryDelayMs;

        for (int attempt = 0; attempt <= maxAttempts; attempt++)
        {
            int bindPort = attempt < maxAttempts ? port : FindFreePort(port);
            if (bindPort < 0)
            {
                GD.PrintErr($"[{BiomeLabel.Tag}] No free port found");
                _listener = null;
                return;
            }

            try
            {
                _listener = new TcpListener(IPAddress.Loopback, bindPort);
                _listener.Server.SetSocketOption(SocketOptionLevel.Socket, SocketOptionName.ReuseAddress, true);
                _listener.Start();
                _port = bindPort;
                if (bindPort != port)
                {
                    GD.Print($"[{BiomeLabel.Tag}] Port {port} unavailable, using fallback :{bindPort}");
                    PortFallback = true;
                }
                break;
            }
            catch (SocketException)
            {
                try { _listener?.Stop(); } catch { }
                _listener = null;

                if (attempt < maxAttempts - 1)
                {
                    GD.Print($"[{BiomeLabel.Tag}] Port {bindPort} busy, retry {attempt + 1}/{maxAttempts}...");
                    Thread.Sleep(baseDelay * (attempt + 1));
                }
            }
        }

        if (_listener == null)
        {
            GD.PrintErr($"[{BiomeLabel.Tag}] Failed to bind after {maxAttempts} attempts");
            return;
        }

        PortFileManager.Write(_port, ProjectSettings.GlobalizePath("res://").TrimEnd('/'));
        Task.Run(() => AcceptLoop(_cts.Token));
    }

    private static int FindFreePort(int preferredPort)
    {
        int start = ProtocolConstants.PortScanStart;
        int end = ProtocolConstants.PortScanEnd;
        for (int p = start; p <= end; p++)
        {
            if (p == preferredPort) continue;
            try
            {
                var l = new TcpListener(IPAddress.Loopback, p);
                l.Start();
                l.Stop();
                return p;
            }
            catch (SocketException) { }
        }
        // OS-assigned fallback
        try
        {
            var l = new TcpListener(IPAddress.Loopback, 0);
            l.Start();
            int assigned = ((IPEndPoint)l.LocalEndpoint).Port;
            l.Stop();
            return assigned;
        }
        catch { return -1; }
    }

    public void Stop()
    {
        _cts?.Cancel();
        _listener?.Stop();
        PortFileManager.Remove(_port);
    }

    private async Task AcceptLoop(CancellationToken token)
    {
        while (!token.IsCancellationRequested)
        {
            if (_listener is null) break;
            TcpClient client;
            try { client = await _listener.AcceptTcpClientAsync().ConfigureAwait(false); }
            catch (ObjectDisposedException) { break; }
            catch (Exception ex)
            {
                Callable.From(() => GD.PrintErr($"[{BiomeLabel.Tag}] Accept error: {ex.Message}")).CallDeferred();
                await Task.Delay(100, token).ConfigureAwait(false);
                continue;
            }

            try { client.NoDelay = true; } catch { }
            _ = HandleClientAsync(client, token);
        }
    }

    private async Task HandleClientAsync(TcpClient client, CancellationToken token)
    {
        using var _ = client;
        var stream = client.GetStream();
        var header = new byte[4];
        Interlocked.Increment(ref _clientCount);
        Callable.From(() => GD.Print($"[{BiomeLabel.Tag}] Client connected")).CallDeferred();

        try
        {
            while (!token.IsCancellationRequested)
            {
                if (!await Wire.ReadExactAsync(stream, header, token).ConfigureAwait(false)) break;

                var len = BinaryPrimitives.ReadUInt32BigEndian(header);
                if (len > MaxMessageSize) break;

                var payload = new byte[len];
                if (!await Wire.ReadExactAsync(stream, payload, token).ConfigureAwait(false)) break;

                var json    = Encoding.UTF8.GetString(payload);
                var cmdName = JsonHelper.ExtractString(json, "cmd");
                var msgId   = JsonHelper.ExtractString(json, "id");

                // Fast path: ping — no main thread needed
                if (cmdName == "ping")
                {
                    await Wire.SendAsync(stream, JsonHelper.Ok(msgId, "pong"), token).ConfigureAwait(false);
                    continue;
                }

                // Dispatch to Godot main thread via CallDeferred, bridge result back via TCS
                var tcs     = new TaskCompletionSource<string>(TaskCreationOptions.RunContinuationsAsynchronously);
                var captured = json;
                Callable.From(() =>
                {
                    try { tcs.TrySetResult(CommandRouter.Dispatch(captured)); }
                    catch (Exception ex) { tcs.TrySetException(ex); }
                }).CallDeferred();

                string response;
                try { response = await tcs.Task.WaitAsync(token).ConfigureAwait(false); }
                catch (OperationCanceledException) { break; }
                catch (Exception ex) { response = JsonHelper.Error(msgId, ex.Message); }

                await Wire.SendAsync(stream, response, token).ConfigureAwait(false);
            }
        }
        catch (OperationCanceledException) { }
        catch (Exception ex)
        {
            Callable.From(() => GD.PrintErr($"[{BiomeLabel.Tag}] Client error: {ex.Message}")).CallDeferred();
        }
        finally
        {
            Interlocked.Decrement(ref _clientCount);
            Callable.From(() => GD.Print($"[{BiomeLabel.Tag}] Client disconnected")).CallDeferred();
        }
    }
}
