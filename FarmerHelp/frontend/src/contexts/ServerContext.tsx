import React, { createContext, useContext, useState, useEffect, useCallback } from 'react';

export type ConnectionStatus = 'connected' | 'checking' | 'offline' | 'unconfigured';

interface ServerContextType {
  serverIp: string;
  serverPort: string;
  baseUrl: string;
  status: ConnectionStatus;
  latencyMs: number | null;
  lastChecked: Date | null;
  errorMessage: string | null;
  saveServerConfig: (ip: string, port: string) => Promise<boolean>;
  testConnection: (customIp?: string, customPort?: string) => Promise<{ ok: boolean; latency: number; error?: string }>;
  checkStatus: () => Promise<void>;
  isNative: boolean;
}

const ServerContext = createContext<ServerContextType | undefined>(undefined);

export const isCapacitorNative = (): boolean => {
  return typeof (window as any).Capacitor !== 'undefined' && 
         typeof (window as any).Capacitor.isNativePlatform === 'function' &&
         (window as any).Capacitor.isNativePlatform();
};

export const getDefaultServerIp = (): string => {
  if (typeof window !== 'undefined' && window.location.hostname && window.location.hostname !== 'localhost') {
    return window.location.hostname;
  }
  return '10.186.136.151';
};

export const getBaseUrl = (): string => {
  const saved = localStorage.getItem('krishi_server_url');
  if (saved && saved.trim()) {
    return saved.trim().replace(/\/+$/, '');
  }
  // If running inside Capacitor Android app or mobile origin
  if (isCapacitorNative() || window.location.origin === 'http://localhost' || window.location.origin === 'capacitor://localhost') {
    return `http://${getDefaultServerIp()}:8000/api`;
  }
  return import.meta.env.VITE_API_URL || '/api';
};

export const ServerProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const isNative = isCapacitorNative();
  
  const [serverIp, setServerIp] = useState<string>(() => {
    return localStorage.getItem('krishi_server_ip') || getDefaultServerIp();
  });
  
  const [serverPort, setServerPort] = useState<string>(() => {
    return localStorage.getItem('krishi_server_port') || '8000';
  });

  const [baseUrl, setBaseUrlState] = useState<string>(getBaseUrl);
  const [status, setStatus] = useState<ConnectionStatus>('checking');
  const [latencyMs, setLatencyMs] = useState<number | null>(null);
  const [lastChecked, setLastChecked] = useState<Date | null>(null);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  const testConnection = useCallback(async (customIp?: string, customPort?: string): Promise<{ ok: boolean; latency: number; error?: string }> => {
    const ip = (customIp || serverIp).trim();
    const port = (customPort || serverPort).trim();
    
    let targetUrl: string;
    if (ip && port) {
      targetUrl = `http://${ip}:${port}/api`;
    } else {
      targetUrl = baseUrl;
    }

    const healthUrl = `${targetUrl}/health`;
    const tStart = performance.now();

    try {
      const controller = new AbortController();
      const timeoutId = setTimeout(() => controller.abort(), 4000);
      
      const res = await fetch(healthUrl, {
        method: 'GET',
        signal: controller.signal,
        headers: { 'Accept': 'application/json' }
      });
      clearTimeout(timeoutId);
      
      const latency = Math.round(performance.now() - tStart);
      if (res.ok) {
        return { ok: true, latency };
      } else {
        return { ok: false, latency, error: `HTTP ${res.status}: Server returned error status.` };
      }
    } catch (err: any) {
      const latency = Math.round(performance.now() - tStart);
      const isAbort = err?.name === 'AbortError';
      const msg = isAbort 
        ? 'Connection timed out after 4 seconds. Ensure phone and laptop are on the same Wi-Fi.'
        : (err?.message || 'Failed to reach laptop backend server.');
      return { ok: false, latency, error: msg };
    }
  }, [serverIp, serverPort, baseUrl]);

  const checkStatus = useCallback(async () => {
    setStatus('checking');
    const res = await testConnection();
    setLastChecked(new Date());
    if (res.ok) {
      setStatus('connected');
      setLatencyMs(res.latency);
      setErrorMessage(null);
    } else {
      setStatus('offline');
      setLatencyMs(null);
      setErrorMessage(res.error || 'Server unreachable');
    }
  }, [testConnection]);

  const saveServerConfig = async (ip: string, port: string): Promise<boolean> => {
    const cleanIp = ip.trim();
    const cleanPort = port.trim() || '8000';
    const newBase = `http://${cleanIp}:${cleanPort}/api`;

    localStorage.setItem('krishi_server_ip', cleanIp);
    localStorage.setItem('krishi_server_port', cleanPort);
    localStorage.setItem('krishi_server_url', newBase);

    setServerIp(cleanIp);
    setServerPort(cleanPort);
    setBaseUrlState(newBase);

    const test = await testConnection(cleanIp, cleanPort);
    setLastChecked(new Date());
    if (test.ok) {
      setStatus('connected');
      setLatencyMs(test.latency);
      setErrorMessage(null);
      return true;
    } else {
      setStatus('offline');
      setLatencyMs(null);
      setErrorMessage(test.error || 'Could not connect to specified server.');
      return false;
    }
  };

  useEffect(() => {
    checkStatus();
    // Periodically verify connection every 30 seconds
    const interval = setInterval(() => {
      checkStatus();
    }, 30000);
    return () => clearInterval(interval);
  }, [checkStatus]);

  return (
    <ServerContext.Provider
      value={{
        serverIp,
        serverPort,
        baseUrl,
        status,
        latencyMs,
        lastChecked,
        errorMessage,
        saveServerConfig,
        testConnection,
        checkStatus,
        isNative
      }}
    >
      {children}
    </ServerContext.Provider>
  );
};

export const useServer = () => {
  const ctx = useContext(ServerContext);
  if (!ctx) {
    throw new Error('useServer must be used within a ServerProvider');
  }
  return ctx;
};
