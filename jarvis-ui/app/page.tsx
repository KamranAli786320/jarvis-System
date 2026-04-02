"use client";
import { useEffect, useState, useRef, useCallback } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { io, Socket } from "socket.io-client";

const BACKEND_URL = "http://localhost:5000";

interface JarvisState {
  status: string;
  is_listening: boolean;
  query: string;
  response: string;
  timestamp: string;
}

const DEFAULT_STATE: JarvisState = {
  status: "Connecting...",
  is_listening: false,
  query: "",
  response: "",
  timestamp: "",
};

// ── Status Helpers ──
const getStatusColor = (s: string, listening: boolean) => {
  if (listening || s === "Listening") return "#ef4444"; // Red for Mic
  if (s === "Speaking") return "#22d3ee"; // Cyan
  if (s === "Processing") return "#f59e0b"; // Orange
  if (s === "Sleeping") return "#1f2937"; // Dark
  return "#22c55e"; // Green for Online
};

// ── Mic Canvas Component ──
function MicVisualizer({ active }: { active: boolean }) {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const rafRef = useRef(0);
  const phase = useRef(0);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d")!;

    const draw = () => {
      rafRef.current = requestAnimationFrame(draw);
      const W = canvas.width, H = canvas.height;
      ctx.clearRect(0, 0, W, H);
      phase.current += active ? 0.1 : 0.02;

      // Draw 3 layers of waves
      [
        { amp: active ? 40 : 5, freq: 0.02, col: "#22d3ee", op: 0.8 },
        { amp: active ? 25 : 3, freq: 0.03, col: "#06b6d4", op: 0.4 },
        { amp: active ? 15 : 2, freq: 0.04, col: "#0891b2", op: 0.2 },
      ].forEach((w) => {
        ctx.beginPath();
        ctx.strokeStyle = w.col;
        ctx.globalAlpha = w.op;
        ctx.lineWidth = 2;
        for (let x = 0; x <= W; x++) {
          const y = H / 2 + Math.sin(x * w.freq + phase.current) * w.amp;
          x === 0 ? ctx.moveTo(x, y) : ctx.lineTo(x, y);
        }
        ctx.stroke();
      });
    };
    draw();
    return () => cancelAnimationFrame(rafRef.current);
  }, [active]);

  return <canvas ref={canvasRef} width={800} height={100} className="w-full h-24" />;
}

export default function JarvisHUD() {
  const [state, setState] = useState<JarvisState>(DEFAULT_STATE);
  const [connected, setConnected] = useState(false);
  const [logs, setLogs] = useState<string[]>([]);
  const socketRef = useRef<Socket | null>(null);

  useEffect(() => {
    // Socket Initialization
    const socket = io(BACKEND_URL, { transports: ["websocket"] });
    socketRef.current = socket;

    socket.on("connect", () => {
      setConnected(true);
      setLogs(prev => ["✓ System Linked", ...prev].slice(0, 5));
    });

    socket.on("status_change", (data: JarvisState) => {
      setState(data);
      if (data.query) setLogs(prev => [`> ${data.query}`, ...prev].slice(0, 5));
    });

    return () => { socket.disconnect(); };
  }, []);

  const color = getStatusColor(state.status, state.is_listening);

  return (
    <div className="min-h-screen bg-[#00080a] text-cyan-400 font-mono p-8 flex flex-col items-center justify-between overflow-hidden">
      
      {/* Top Bar */}
      <div className="w-full flex justify-between items-center border-b border-cyan-900/50 pb-4">
        <div className="flex items-center gap-4">
          <div className={`w-3 h-3 rounded-full animate-pulse ${connected ? 'bg-green-500' : 'bg-red-500'}`} />
          <span className="text-xs tracking-widest uppercase">Jarvis v3.2 Protocol</span>
        </div>
        <div className="text-right">
          <p className="text-[10px] text-cyan-700">USER AUTHENTICATED</p>
          <p className="text-sm font-bold">KAMRAN ALI</p>
        </div>
      </div>

      {/* Main Core View */}
      <div className="relative flex flex-col items-center">
        {/* Central Ring */}
        <motion.div 
          animate={{ rotate: 360, scale: state.is_listening ? 1.1 : 1 }}
          transition={{ duration: 10, repeat: Infinity, ease: "linear" }}
          style={{ borderColor: color, boxShadow: `0 0 40px ${color}33` }}
          className="w-64 h-64 rounded-full border-2 border-dashed flex items-center justify-center relative"
        >
          <div className="absolute inset-4 rounded-full border border-cyan-900/30 animate-ping" />
          <span className="text-4xl font-black tracking-tighter" style={{ color }}>J</span>
        </motion.div>

        {/* Status Label */}
        <div className="mt-8 text-center">
          <h2 className="text-2xl font-bold tracking-[0.5em] uppercase mb-2" style={{ color }}>
            {state.status}
          </h2>
          <div className="h-1 w-48 bg-cyan-950 mx-auto overflow-hidden">
            <motion.div 
              animate={{ x: ["-100%", "100%"] }}
              transition={{ repeat: Infinity, duration: 2 }}
              className="h-full w-1/2 bg-cyan-400"
            />
          </div>
        </div>
      </div>

      {/* Bottom Interface */}
      <div className="w-full max-w-4xl space-y-6">
        {/* Mic Waves */}
        <div className="bg-cyan-950/10 border border-cyan-900/30 rounded-lg p-4">
           <MicVisualizer active={state.is_listening || state.status === "Listening"} />
        </div>

        {/* Logs & Response */}
        <div className="grid grid-cols-2 gap-4 h-32">
          <div className="border border-cyan-900/20 p-3 overflow-hidden">
            <p className="text-[10px] text-cyan-700 mb-2 uppercase">Command Logs</p>
            {logs.map((log, i) => (
              <p key={i} className="text-xs opacity-50 truncate">{log}</p>
            ))}
          </div>
          <div className="border border-cyan-900/20 p-3 bg-cyan-400/5">
            <p className="text-[10px] text-cyan-700 mb-2 uppercase">Jarvis Response</p>
            <p className="text-sm leading-tight italic">
               {state.response || "Waiting for command..."}
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}