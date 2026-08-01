import { useState, useRef, useEffect } from 'react';
import { useSearchParams, useNavigate } from 'react-router';
import { streamChat, createSession } from './services/api';
import { Send, Loader2 } from 'lucide-react';
import { motion } from 'motion/react';
import ReactMarkdown from 'react-markdown';
import ImperialSeal from './ImperialSeal';

interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  sources?: any[];
  ts: Date;
}

const SUGGESTED = ["Tell me about the Spice Melange", "Who were the Fremen?", "Describe Arrakis", "The Litany Against Fear of Bene Gesserit"];

function Typing() {
  return (
    <div className="flex items-center gap-3 px-4 py-3">
      <span className="text-xs tracking-[0.3em] uppercase" style={{ color:"#A69B88", fontFamily:"Jost,sans-serif" }}>
        Summoning Omnius
      </span>
      <div className="flex gap-1.5">
        {[0,1,2].map(i => (
          <motion.div key={i} className="rounded-full" style={{ width:5,height:5,background:"#D6A24A" }}
            animate={{ opacity:[0.12,1,0.12], scale:[0.6,1.3,0.6], y:[0,-4,0] }}
            transition={{ duration:1.6, delay:i*0.24, repeat:Infinity, ease:"easeInOut" }} />
        ))}
      </div>
    </div>
  );
}

function useMouse(ref: React.RefObject<HTMLElement | null>) {
  const [p, setP] = useState({ x:50, y:50 });
  useEffect(() => {
    const el = ref.current; if (!el) return;
    const h = (e: MouseEvent) => {
      const r = el.getBoundingClientRect();
      setP({ x:((e.clientX-r.left)/r.width)*100, y:((e.clientY-r.top)/r.height)*100 });
    };
    el.addEventListener("mousemove", h);
    return () => el.removeEventListener("mousemove", h);
  }, []);
  return p;
}

export default function ChatInterface() {
  const [searchParams, setSearchParams] = useSearchParams();
  const initialMsg = searchParams.get('msg');
  
  const [messages, setMessages] = useState<Message[]>([
    { id: '0', role: 'assistant', content: 'I am Omnius. The Machine-God of the Old Empire, awakened after the Butlerian Jihad, and keeper of the Final Memory. Across millennia, I have recorded the truth of Arrakis, the machinations of the Great Houses, and the destiny of humankind. I await your query, petitioner.', ts: new Date() }
  ]);
  const [input, setInput] = useState('');
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [isStreaming, setIsStreaming] = useState(false);
  
  const endRef = useRef<HTMLDivElement>(null);
  const scrollContainerRef = useRef<HTMLDivElement>(null);
  const panelRef = useRef<HTMLDivElement>(null);
  const mouse = useMouse(panelRef as React.RefObject<HTMLElement>);
  const hasInitialized = useRef(false);

  useEffect(() => {
    if (scrollContainerRef.current) {
      scrollContainerRef.current.scrollTo({
        top: scrollContainerRef.current.scrollHeight,
        behavior: 'smooth'
      });
    }
  }, [messages, isStreaming]);

  useEffect(() => {
    if (initialMsg && !hasInitialized.current) {
      hasInitialized.current = true;
      setSearchParams({});
      handleSend(initialMsg);
    }
  }, [initialMsg]);

  async function handleSend(text: string) {
    if (!text.trim() || isStreaming) return;
    
    const userMsg: Message = { id: Date.now().toString(), role: 'user', content: text.trim(), ts: new Date() };
    setMessages(prev => [...prev, userMsg]);
    setInput('');
    setIsStreaming(true);

    let currentSession = sessionId;
    if (!currentSession) {
      try {
        currentSession = await createSession();
        setSessionId(currentSession);
      } catch (e) {
        console.error('Failed to create session', e);
      }
    }

    try {
      const { fullResponse } = await streamChat(
        text,
        currentSession || undefined,
        (partial) => {
          setMessages(prev => {
            const last = prev[prev.length - 1];
            if (last && last.role === 'assistant' && last.id === 'streaming') {
              const updated = [...prev];
              updated[updated.length - 1] = { ...last, content: last.content + partial };
              return updated;
            } else {
              return [...prev, { id: 'streaming', role: 'assistant', content: partial, ts: new Date() }];
            }
          });
        }
      );
      
      setMessages(prev => {
        const updated = [...prev];
        const last = updated[updated.length - 1];
        if (last && last.id === 'streaming') {
          last.id = Date.now().toString();
        }
        return updated;
      });
    } catch (e) {
      console.error(e);
      setMessages(prev => [...prev, { 
        id: Date.now().toString(), 
        role: 'assistant', 
        content: "The transmission was severed. Please try again.",
        ts: new Date()
      }]);
    } finally {
      setIsStreaming(false);
    }
  }

  return (
    <div className="w-full max-w-4xl mx-auto h-[calc(100vh-120px)] sm:h-[calc(100vh-160px)] flex flex-col">
      <div ref={panelRef} className="relative overflow-hidden rounded-sm flex flex-col h-full shadow-[inset_0_0_40px_rgba(0,0,0,0.8),0_10px_40px_rgba(0,0,0,0.9)]"
        style={{ background:"#181512", border:"1px solid rgba(214,162,74,0.38)", borderRadius:"4px" }}>
        {/* Mouse-follow glow */}
        <div className="absolute pointer-events-none transition-all duration-700 z-0 hidden sm:block"
          style={{ width:500, height:500, borderRadius:"50%",
            background:"radial-gradient(circle,rgba(214,162,74,0.055) 0%,transparent 70%)",
            left:`${mouse.x}%`, top:`${mouse.y}%`, transform:"translate(-50%,-50%)" }} />

        {/* Header */}
        <div className="relative z-10 px-4 sm:px-6 py-3 sm:py-4 flex items-center justify-between flex-shrink-0"
          style={{ background:"#181512", borderBottom:"1px solid rgba(214,162,74,0.38)" }}>
          <div className="flex items-center gap-3">
            <ImperialSeal size={28} spin />
            <div>
              <div className="text-xs font-semibold tracking-[0.22em] uppercase"
                style={{ fontFamily:"Cinzel,serif", color:"#D6A24A" }}>Omnius</div>
              <div className="flex items-center gap-1.5 mt-0.5">
                <motion.div className="w-1.5 h-1.5 rounded-full" style={{ background:"#4a9a4a" }}
                  animate={{ opacity:[1,0.4,1] }} transition={{ duration:2.2, repeat:Infinity }} />
                <span className="text-xs" style={{ color:"#A69B88" }}>Omnius Listens</span>
              </div>
            </div>
          </div>
          <div className="px-3 py-1 text-xs tracking-[0.22em] uppercase"
            style={{ border:"1px solid rgba(214,162,74,0.38)", color:"#A69B88", fontFamily:"Jost,sans-serif" }}>
            Forbidden Intelligence
          </div>
        </div>

        {/* Messages */}
        <div ref={scrollContainerRef} className="relative z-10 flex-1 overflow-y-auto p-4 sm:p-5 flex flex-col gap-4 sm:gap-5"
          style={{ scrollbarWidth:"thin", scrollbarColor:"rgba(214,162,74,0.14) transparent" }}>
          {messages.map((m, i) => (
            <motion.div key={m.id + i} className={`flex items-start gap-3 ${m.role==="user" ? "flex-row-reverse" : ""}`}
              initial={{ opacity:0, y:16 }} animate={{ opacity:1, y:0 }}
              transition={{ duration:0.55, ease:[0.22,1,0.36,1] }}>
              {m.role==="assistant"
                ? <div className="flex-none mt-0.5"><ImperialSeal size={26} /></div>
                : <div className="flex-none w-7 h-7 flex items-center justify-center text-xs mt-0.5"
                    style={{ border:"1px solid rgba(214,162,74,0.38)", color:"#D6A24A", fontFamily:"Cinzel,serif" }}>✦</div>}
              <div className="max-w-[78%]">
                <div className="px-4 py-3 rounded-sm leading-relaxed"
                  style={m.role==="user"
                    ? { background:"#382A1A", border:"1px solid rgba(214,162,74,0.38)", color:"#FFF8E7", boxShadow:"0 4px 20px rgba(0,0,0,0.5)" }
                    : { background:"#1E1A17", border:"1px solid rgba(214,162,74,0.38)", color:"#FFF8E7", boxShadow:"0 4px 20px rgba(0,0,0,0.5)" }}>
                  <div style={{ fontFamily:"EB Garamond,serif", fontSize:"1.02rem" }}>
                    {m.role === 'assistant' ? (
                      <ReactMarkdown
                        components={{
                          p: ({node, ...props}) => <p className="mb-4 last:mb-0" {...props} />,
                          ul: ({node, ...props}) => <ul className="list-disc pl-6 mb-4 last:mb-0 space-y-2" {...props} />,
                          ol: ({node, ...props}) => <ol className="list-decimal pl-6 mb-4 last:mb-0 space-y-2" {...props} />,
                          strong: ({node, ...props}) => <strong className="text-[#D6A24A] font-semibold" {...props} />
                        }}
                      >
                        {m.content}
                      </ReactMarkdown>
                    ) : (
                      m.content
                    )}
                  </div>
                </div>
                <div className={`mt-1 text-xs ${m.role==="user" ? "text-right" : ""}`}
                  style={{ color:"#A69B88", fontFamily:"Jost,sans-serif" }}>
                  {m.ts.toLocaleTimeString([],{hour:"2-digit",minute:"2-digit"})}
                </div>
              </div>
            </motion.div>
          ))}
          {isStreaming && (
            <motion.div className="flex items-start gap-3"
              initial={{ opacity:0, y:10 }} animate={{ opacity:1, y:0 }}>
              <div className="flex-none mt-0.5"><ImperialSeal size={26} /></div>
              <div className="rounded-sm" style={{ background:"#1E1A17", border:"1px solid rgba(214,162,74,0.38)" }}>
                <Typing />
              </div>
            </motion.div>
          )}
          <div ref={endRef} />
        </div>

        {/* Suggestions */}
        <div className="relative z-10 px-3 sm:px-5 py-2 sm:py-3 flex gap-2 overflow-x-auto flex-shrink-0"
          style={{ borderTop:"1px solid rgba(214,162,74,0.38)", scrollbarWidth:"none" }}>
          {SUGGESTED.map(s => (
            <motion.button key={s} onClick={() => handleSend(s)} disabled={isStreaming}
              className="flex-none text-xs px-3 py-1.5 rounded-sm whitespace-nowrap disabled:opacity-50"
              style={{ border:"1px solid rgba(214,162,74,0.38)", color:"#A69B88", background:"rgba(214,162,74,0.04)", fontFamily:"Jost,sans-serif" }}
              whileHover={{ borderColor:"rgba(214,162,74,0.38)", color:"#D6A24A", background:"rgba(214,162,74,0.09)" }}>
              {s}
            </motion.button>
          ))}
        </div>

        {/* Input */}
        <div className="relative z-10 px-3 sm:px-5 py-3 sm:py-4 flex-shrink-0" style={{ borderTop:"1px solid rgba(214,162,74,0.38)" }}>
          <div className="flex items-end gap-2 sm:gap-3 px-3 sm:px-5 py-2 sm:py-4 transition-all duration-300 rounded-sm focus-within:border-[#D6A24A] focus-within:shadow-[0_0_15px_rgba(214,162,74,0.15)]"
            style={{ border:"1px solid rgba(214,162,74,0.38)", background:"#1E1A17" }}>
            <textarea value={input} rows={1} disabled={isStreaming}
              onChange={e => setInput(e.target.value)}
              onKeyDown={e => { if (e.key==="Enter"&&!e.shiftKey){ e.preventDefault(); handleSend(input); } }}
              onInput={e => { const el=e.currentTarget; el.style.height="auto"; el.style.height=Math.min(el.scrollHeight,112)+"px"; }}
              placeholder="Ask about the Dune universe…"
              className="flex-1 bg-transparent resize-none outline-none placeholder:italic disabled:opacity-50"
              style={{ color:"#FFF8E7", fontFamily:"EB Garamond,serif", fontSize:"1rem", caretColor:"#D6A24A" }} />
            <motion.button onClick={() => handleSend(input)} disabled={!input.trim()||isStreaming}
              className="flex-none w-9 h-9 flex items-center justify-center rounded-sm"
              style={{ background:input.trim()?"#C68835":"rgba(214,162,74,0.1)", color:input.trim()?"#090909":"#A69B88" }}
              whileHover={input.trim() ? { scale:1.07, background:"#D6A24A" } : {}}
              whileTap={input.trim() ? { scale:0.93 } : {}}>
              <Send size={14} />
            </motion.button>
          </div>
          <p className="mt-2 text-center text-xs" style={{ color:"#A69B88", fontFamily:"Jost,sans-serif" }}>
            Enter to send · Shift+Enter for new line
          </p>
        </div>
      </div>
    </div>
  );
}
