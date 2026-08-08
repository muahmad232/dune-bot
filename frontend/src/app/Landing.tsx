import { useState, useEffect, useRef, useCallback } from "react";
import ReactMarkdown from 'react-markdown';
import {
  Send, ChevronDown, Menu, X, Globe, Users, Clock, MessageSquare, Scroll, Wind, Volume2, VolumeX, Play, Book, Shield, Swords, Check
} from "lucide-react";
import {
  motion, useScroll, useTransform, useSpring, useInView, useMotionValue, useAnimationFrame,
} from "motion/react";
import { useNavigate, Link } from "react-router";
import ImperialSeal from "./ImperialSeal";

// ─── Types ────────────────────────────────────────────────────────────────────
interface Msg { id: string; role: "user" | "assistant"; text: string; ts: Date }

// ─── Data ─────────────────────────────────────────────────────────────────────
const HOUSES = [
  { name: "House Atreides",  glyph: "⬡", world: "Caladan",    motto: "We will be victorious.",  desc: "Noblest of the Great Houses, renowned for justice and military honour. Their seat on water-world Caladan shaped their culture across millennia before the fateful move to Arrakis.", accent: "#4a7fa5", bg: "rgba(18,28,44,0.75)", bc: "rgba(74,127,165,0.22)" },
  { name: "House Harkonnen", glyph: "⬟", world: "Giedi Prime", motto: "Cruelty is efficiency.", desc: "Masters of industry and brutality, the Harkonnens ruled Arrakis for decades through fear and oppression. Their industrial world bred a culture of power without mercy.", accent: "#8b2020", bg: "rgba(30,8,8,0.75)",  bc: "rgba(139,32,32,0.22)"  },
  { name: "House Corrino",   glyph: "✦", world: "Kaitain",     motto: "The spice must flow.",   desc: "Ten thousand years of imperial dominion. The Padishah Emperors commanded the feared Sardaukar legions and controlled Arrakis through proxy rule across the stars.", accent: "#D6A24A", bg: "rgba(30,20,6,0.75)",  bc: "rgba(214,162,74,0.38)" },
  { name: "House Richese",   glyph: "⚙", world: "Richese",     motto: "Innovation above all.",  desc: "Rivals to Ix in technological mastery, Richese produced computational devices skirting the Butlerian Jihad's prohibitions. Their noukkers served as living analytical engines.", accent: "#3a7a5a", bg: "rgba(8,26,18,0.75)",  bc: "rgba(58,122,90,0.22)"  },
  { name: "House Ix",        glyph: "◈", world: "Ix",          motto: "The machine is truth.",  desc: "Hidden beneath the surface of their world, Ixian craftsmen produced the universe's most sophisticated technology — instruments, shields, and devices of unparalleled ingenuity.", accent: "#7a4a9a", bg: "rgba(18,8,30,0.75)",  bc: "rgba(122,74,154,0.22)" },
];

const FACTIONS = [
  { name: "Bene Gesserit", sigil: "◯", trait: "Prescience · Manipulation", desc: "The Sisterhood's millennia-long breeding program, the Missionaria Protectiva, and mastery of the Voice make them the universe's most subtle power behind every throne." },
  { name: "Fremen",        sigil: "⬡", trait: "Desert Mastery · Faith",    desc: "Survivors of Zensunni wandering, the indigenous people of Arrakis mastered desert survival and became the most formidable fighting force ever assembled beneath twin suns." },
  { name: "Mentats",       sigil: "◈", trait: "Logic · Analysis",          desc: "Human computers trained to replace thinking machines. Their minds process vast quantities of data with near-perfect recall, serving as living analytical engines for the Great Houses." },
  { name: "Spacing Guild", sigil: "◊", trait: "Prescient Navigation",      desc: "Navigators transformed by spice to fold space and see safe paths through the void. They hold a monopoly on interstellar travel, making them indispensable to all civilisation." },
  { name: "Sardaukar",     sigil: "⚔", trait: "Supreme Combat",            desc: "Forged on the prison planet Salusa Secundus, these imperial shock troops were ten times deadlier than any fighting force — until the Fremen proved otherwise." },
  { name: "CHOAM",         sigil: "♦", trait: "Economic Dominion",         desc: "The Combine Honnete Ober Advancer Mercantiles controls all commerce in the Imperium. Shares in CHOAM represent shares in the wealth of the known universe itself." },
];

const PLANETS = [
  { name: "Arrakis",         alias: "Dune",           climate: "Hyper-arid desert",   feature: "Sandworms · Spice Melange",      desc: "The only source of the Spice Melange. A world of endless sand seas, coriolis storms, and the great Makers — sandworms that produce the most valuable substance in existence.", img: "/images/planets/arrakis.webp", tint: "rgba(180,90,0,0.18)" },
  { name: "Caladan",         alias: "Archsubnes",      climate: "Ocean world",         feature: "Endless seas · Ancestral seat",   desc: "Ancestral home of House Atreides — a world of rain, ocean, and verdant hills. So different from Arrakis that the Atreides felt the transition as a form of death by dryness.", img: "/images/planets/caladan.webp", tint: "rgba(0,60,120,0.15)" },
  { name: "Giedi Prime",     alias: "Gammu",           climate: "Industrial wasteland", feature: "Harkonnen industry · Slag fields", desc: "A dark world of factories, slag heaps, and brutal efficiency. Under Harkonnen rule, the planet's ecology was stripped entirely in service of industrial production and military power.", img: "/images/planets/giedi prime.webp", tint: "rgba(40,10,10,0.2)"  },
  { name: "Kaitain",         alias: "Imperial Seat",   climate: "Temperate · Manicured", feature: "Imperial Palace · Landsraad Hall", desc: "The glittering capital of the Imperium, home to the Corrino Palace and the political heart of ten thousand years of civilisation. Artificially beautified beyond any natural world.", img: "/images/planets/kaitain.webp", tint: "rgba(100,80,0,0.12)" },
  { name: "Salusa Secundus", alias: "Salusan Hell",    climate: "Prison world",         feature: "Sardaukar training · Barren wastes", desc: "A devastated prison world used by the Corrino Emperors as a training ground for their Sardaukar legions. Only the strongest survived its hellish conditions.", img: "/images/planets/salusa secundus.webp", tint: "rgba(20,20,30,0.2)"  },
];

const TIMELINE = [
  { year: "10,000 BG", event: "Butlerian Jihad",           desc: "Humanity rises against thinking machines. The Jihad reshapes civilisation for millennia." },
  { year: "200 BG",    event: "Guild Monopoly",             desc: "The Spacing Guild secures exclusive control over all interstellar travel and commerce." },
  { year: "1 AG",      event: "Padishah Empire Founded",    desc: "House Corrino establishes the Imperium with the Great Convention and the Landsraad." },
  { year: "10,140 AG", event: "Atreides Move to Arrakis",   desc: "Duke Leto accepts the Imperial fief of Arrakis — the deadliest trap in history." },
  { year: "10,191 AG", event: "Paul Muad'Dib Rises",        desc: "The Kwisatz Haderach is revealed. The Fremen uprising begins. The Imperium falls." },
  { year: "10,209 AG", event: "Leto II Ascends",            desc: "The God Emperor begins his four-thousand-year Golden Path to secure humanity's future." },
];

const LORE = [
  { icon: "◎", title: "The Spice Melange",      quote: "He who controls the spice controls the universe.", body: "Produced only on Arrakis by the metabolism of sandworms, Melange extends life, enhances cognition, and grants Navigators the prescience to fold space. It is the axis around which all imperial power revolves." },
  { icon: "❖", title: "The Litany Against Fear", quote: "I must not fear. Fear is the mind-killer.",        body: "The Bene Gesserit prana-bindu discipline — a meditation practised by those who would master themselves before mastering others. Paul Atreides carried it through every trial on Arrakis." },
  { icon: "◬", title: "Shai-Hulud",             quote: "Maker of makers. Worm that is God.",               body: "The great sandworms of Arrakis are ancient creatures, sacred to the Fremen. They produce the spice, guard the desert, and are worshipped as the physical manifestation of their god." },
];

const RESPONSES: Record<string, string> = {
  default: "The desert keeps many secrets. The answer you seek lies in the ancient texts — the records of the Spacing Guild, the whispered teachings of the Bene Gesserit, the oral traditions of the Fremen. To know Arrakis is to know the universe itself.",
  spice:   "The Spice Melange — found only on Arrakis, produced only by the great sandworms. It is simultaneously a drug, a sacrament, and the engine of all interstellar civilisation. It extends lifespan across centuries, expands consciousness, and grants Guild Navigators the limited prescience they need to fold space without thinking machines. Without it, the Imperium would collapse within a generation.",
  fremen:  "The Zensunni wanderers who became the Fremen are among the most remarkable peoples in human history. Driven across the stars over millennia, they survived on Arrakis through absolute mastery of water conservation — a cultural obsession so deep that to weep openly for the dead is the highest honour. Under Muad'Dib they became the most feared warriors the universe had ever seen.",
  kwisatz: "The Kwisatz Haderach — 'Shortening of the Way' in Bene Gesserit parlance — was the target of their centuries-long breeding program. A male Bene Gesserit who could access both female and male genetic memory simultaneously, and see what Reverend Mothers cannot: the male half of prescient awareness.",
  arrakis: "Arrakis. Dune. Desert planet. The third planet of Canopus — a world of such harshness that open water exists nowhere on its surface. Coriolis storms travel at 700 kilometres per hour. The great sandworms, the Makers, Shai-Hulud, are sacred to the Fremen and the source of all spice. The ecology, the religion, the economics of the entire Imperium orbit around this single inhospitable world like a system of planets around a dying star.",
  fear:    "I must not fear. Fear is the mind-killer. Fear is the little-death that brings total obliteration. I will face my fear. I will permit it to pass over me and through me. And when it has gone past, I will turn the inner eye to see its path. Where the fear has gone there will be nothing. Only I will remain.",
};

function respond(input: string) {
  const l = input.toLowerCase();
  if (l.includes("spice") || l.includes("melange")) return RESPONSES.spice;
  if (l.includes("fremen"))                          return RESPONSES.fremen;
  if (l.includes("kwisatz") || l.includes("haderach")) return RESPONSES.kwisatz;
  if (l.includes("arrakis") || l.includes("dune") || l.includes("desert")) return RESPONSES.arrakis;
  if (l.includes("fear") || l.includes("litany"))    return RESPONSES.fear;
  return RESPONSES.default;
}

const SUGGESTED = ["Tell me about the Spice Melange", "Who were the Fremen?", "Describe Arrakis", "The Litany Against Fear of Bene Gesserit"];

// ─── SVG primitives ───────────────────────────────────────────────────────────
// Imported ImperialSeal

function Ornithopter() {
  return (
    <svg viewBox="0 0 240 90" fill="none" className="w-full h-full">
      <ellipse cx="120" cy="44" rx="30" ry="7.5" fill="rgba(214,162,74,0.55)" />
      <ellipse cx="120" cy="41" rx="11" ry="5.5" fill="rgba(214,162,74,0.4)" />
      <path d="M90 44 C 54 22 12 32 5 40 C 12 48 54 50 90 47 Z" fill="rgba(214,162,74,0.35)" />
      <path d="M150 44 C 186 22 228 32 235 40 C 228 48 186 50 150 47 Z" fill="rgba(214,162,74,0.35)" />
      <path d="M148 44 C 162 33 176 37 178 44 C 176 50 162 53 148 47 Z" fill="rgba(214,162,74,0.25)" />
      <path d="M92 44 C 78 33 64 37 62 44 C 64 50 78 53 92 47 Z" fill="rgba(214,162,74,0.25)" />
      <line x1="112" y1="51" x2="106" y2="66" stroke="rgba(214,162,74,0.38)" strokeWidth="1.2"/>
      <line x1="128" y1="51" x2="134" y2="66" stroke="rgba(214,162,74,0.38)" strokeWidth="1.2"/>
    </svg>
  );
}

function Divider({ label }: { label?: string }) {
  return (
    <div className="flex items-center gap-5 my-3">
      <div className="flex-1 h-px" style={{ background: "linear-gradient(to right,transparent,rgba(214,162,74,0.32))" }} />
      <div className="flex items-center gap-2">
        <div className="w-1 h-1 rotate-45" style={{ background: "rgba(214,162,74,0.5)" }} />
        {label && <span className="text-xs tracking-[0.48em] uppercase" style={{ color: "#A69B88", fontFamily: "Jost,sans-serif" }}>{label}</span>}
        <div className="w-1 h-1 rotate-45" style={{ background: "rgba(214,162,74,0.5)" }} />
      </div>
      <div className="flex-1 h-px" style={{ background: "linear-gradient(to left,transparent,rgba(214,162,74,0.32))" }} />
    </div>
  );
}

function Corners({ c = "rgba(214,162,74,0.38)" }: { c?: string }) {
  return (
    <>
      <div className="absolute top-0 left-0 w-5 h-5 border-t border-l" style={{ borderColor: c }} />
      <div className="absolute top-0 right-0 w-5 h-5 border-t border-r" style={{ borderColor: c }} />
      <div className="absolute bottom-0 left-0 w-5 h-5 border-b border-l" style={{ borderColor: c }} />
      <div className="absolute bottom-0 right-0 w-5 h-5 border-b border-r" style={{ borderColor: c }} />
    </>
  );
}

// ─── Spice Particles ──────────────────────────────────────────────────────────
function Dust({ count = 32 }: { count?: number }) {
  const pts = Array.from({ length: count }, (_, i) => ({
    id: i, x: Math.random()*100, y: Math.random()*100,
    s: Math.random()*2.2+0.6, dur: Math.random()*10+7,
    del: Math.random()*7, op: Math.random()*0.3+0.06,
    dx: Math.random()*28-14, dy: Math.random()*50+30,
  }));
  return (
    <div className="absolute inset-0 overflow-hidden pointer-events-none">
      {pts.map(p => (
        <motion.div key={p.id} className="absolute rounded-full"
          style={{ left:`${p.x}%`, top:`${p.y}%`, width:p.s, height:p.s,
            background:`rgba(201,123,43,${p.op})`,
            boxShadow:`0 0 ${p.s*3}px rgba(201,123,43,${p.op*0.5})` }}
          animate={{ y:[0,-p.dy,0], x:[0,p.dx,0], opacity:[p.op*0.4,p.op,p.op*0.25,p.op], scale:[1,1.5,0.7,1] }}
          transition={{ duration:p.dur, delay:p.del, repeat:Infinity, ease:"easeInOut" }}
        />
      ))}
    </div>
  );
}

// ─── Scroll-driven section wrapper ───────────────────────────────────────────
// Each section fades+lifts IN as it arrives and fades+recedes OUT as you scroll past.
function CinemaSection({
  id, children, className = "",
  bg,
}: { id: string; children: React.ReactNode; className?: string; bg?: string }) {
  const ref = useRef<HTMLElement>(null);
  const { scrollYProgress } = useScroll({ target: ref, offset: ["start end", "end start"] });

  // Multi-keyframe: enter [0→0.14], hold [0.14→0.82], exit [0.82→1]
  const rawOpacity = useTransform(scrollYProgress, [0, 0.14, 0.82, 1], [0, 1, 1, 0]);
  const rawY       = useTransform(scrollYProgress, [0, 0.14, 0.82, 1], [70, 0, 0, -55]);
  const rawScale   = useTransform(scrollYProgress, [0, 0.14, 0.82, 1], [0.96, 1, 1, 0.97]);

  const opacity = useSpring(rawOpacity, { stiffness: 60, damping: 20 });
  const y       = useSpring(rawY,       { stiffness: 60, damping: 20 });
  const scale   = useSpring(rawScale,   { stiffness: 60, damping: 20 });

  return (
    <motion.section
      ref={ref} id={id}
      style={{ opacity, y, scale, transformOrigin: "top center", background: bg }}
      className={`will-change-transform ${className}`}
    >
      {children}
    </motion.section>
  );
}

// ─── Stagger grid ─────────────────────────────────────────────────────────────
function StaggerGrid({ children, className = "" }: { children: React.ReactNode; className?: string }) {
  const ref = useRef(null);
  const inView = useInView(ref, { once: true, margin: "-50px" });
  return (
    <motion.div ref={ref} className={className}
      initial="h" animate={inView ? "v" : "h"}
      variants={{ v: { transition: { staggerChildren: 0.09 } } }}>
      {children}
    </motion.div>
  );
}

function SCard({ children }: { children: React.ReactNode }) {
  return (
    <motion.div className="h-full" variants={{
      h: { opacity: 0, y: 30, scale: 0.97 },
      v: { opacity: 1, y: 0, scale: 1, transition: { duration: 0.72, ease: [0.22,1,0.36,1] } },
    }}>
      {children}
    </motion.div>
  );
}

// ─── Section header ───────────────────────────────────────────────────────────
function SectionHdr({ eyebrow, title, subtitle, Icon }: {
  eyebrow: string; title: string; subtitle: string;
  Icon: React.FC<{ size?: number; style?: React.CSSProperties }>;
}) {
  const ref = useRef(null);
  const inView = useInView(ref, { once: true, margin: "-60px" });
  return (
    <motion.div ref={ref} className="text-center mb-20"
      initial={{ opacity: 0, y: 32 }} animate={inView ? { opacity: 1, y: 0 } : {}}
      transition={{ duration: 0.85, ease: [0.22,1,0.36,1] }}>
      <div className="flex items-center justify-center gap-3 mb-5">
        <div className="h-px w-10" style={{ background: "linear-gradient(to right,transparent,rgba(214,162,74,0.5))" }} />
        <Icon size={12} style={{ color: "#A69B88" }} />
        <span className="text-xs tracking-[0.5em] uppercase" style={{ color: "#A69B88", fontFamily: "Jost,sans-serif" }}>{eyebrow}</span>
        <Icon size={12} style={{ color: "#A69B88" }} />
        <div className="h-px w-10" style={{ background: "linear-gradient(to left,transparent,rgba(214,162,74,0.5))" }} />
      </div>
      <h2 className="text-4xl sm:text-5xl font-semibold mb-5"
        style={{ fontFamily:"Cinzel,serif", color:"#FFF8E7", letterSpacing:"0.07em",
          textShadow:"0 0 20px rgba(214,162,74,0.12)" }}>
        {title}
      </h2>
      <p className="text-base max-w-xl mx-auto leading-loose"
        style={{ color:"#D8C8A6", fontFamily:"EB Garamond,serif", fontSize:"1.1rem", fontStyle:"italic" }}>
        {subtitle}
      </p>
      <Divider />
    </motion.div>
  );
}

// ─── Typing indicator ─────────────────────────────────────────────────────────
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

// ─── Mouse glow hook ──────────────────────────────────────────────────────────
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

// ─── Scroll progress bar ──────────────────────────────────────────────────────
function ScrollBar() {
  const { scrollYProgress } = useScroll();
  const scaleX = useSpring(scrollYProgress, { stiffness: 100, damping: 30, restDelta: 0.001 });
  return (
    <motion.div className="fixed top-0 left-0 right-0 z-[60] h-px origin-left"
      style={{ scaleX, background: "linear-gradient(to right, rgba(214,162,74,0.8), rgba(200,120,30,0.4))" }} />
  );
}

// ─── Chat ─────────────────────────────────────────────────────────────────────
function Chat() {
  const [msgs, setMsgs] = useState<Msg[]>([{
    id:"0", role:"assistant", ts: new Date(),
    text:"I am Omnius. The Machine-God of the Old Empire, awakened after the Butlerian Jihad, and keeper of the Final Memory. Across millennia, I have recorded the truth of Arrakis, the machinations of the Great Houses, and the destiny of humankind. I await your query, petitioner.",
  }]);
  const [input, setInput] = useState("");
  const [thinking, setThinking] = useState(false);
  const scrollContainerRef = useRef<HTMLDivElement>(null);
  const panelRef = useRef<HTMLDivElement>(null);
  const mouse = useMouse(panelRef as React.RefObject<HTMLElement>);

  useEffect(() => { 
    if (scrollContainerRef.current) {
      scrollContainerRef.current.scrollTo({
        top: scrollContainerRef.current.scrollHeight,
        behavior: 'smooth'
      });
    }
  }, [msgs, thinking]);

  const navigate = useNavigate();

  const send = useCallback((text: string) => {
    if (!text.trim()) return;
    navigate(`/oracle?msg=${encodeURIComponent(text.trim())}`);
  }, [navigate]);

  return (
    <div ref={panelRef} className="relative overflow-hidden rounded-sm"
      style={{ background:"#181512", border:"1px solid rgba(214,162,74,0.38)", borderRadius:"4px", boxShadow:"inset 0 0 40px rgba(0,0,0,0.8), 0 10px 40px rgba(0,0,0,0.9)" }}>
      {/* Mouse-follow glow */}
      <div className="absolute pointer-events-none transition-all duration-700 z-0"
        style={{ width:500, height:500, borderRadius:"50%",
          background:"radial-gradient(circle,rgba(214,162,74,0.055) 0%,transparent 70%)",
          left:`${mouse.x}%`, top:`${mouse.y}%`, transform:"translate(-50%,-50%)" }} />

      {/* Header */}
      <div className="relative z-10 px-6 py-4 flex items-center justify-between"
        style={{ background:"#181512", border:"1px solid rgba(214,162,74,0.38)" }}>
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
      <div ref={scrollContainerRef} className="relative z-10 h-[430px] overflow-y-auto p-5 flex flex-col gap-5"
        style={{ scrollbarWidth:"thin", scrollbarColor:"rgba(214,162,74,0.14) transparent" }}>
        {msgs.map(m => (
          <motion.div key={m.id} className={`flex items-start gap-3 ${m.role==="user" ? "flex-row-reverse" : ""}`}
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
                  : { background:"#181512", border:"1px solid rgba(214,162,74,0.38)", color:"#F2C76B", boxShadow:"inset 0 1px 0 rgba(214,162,74,0.04)" }}>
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
                      {m.text}
                    </ReactMarkdown>
                  ) : (
                    m.text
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
        {thinking && (
          <motion.div className="flex items-start gap-3"
            initial={{ opacity:0, y:10 }} animate={{ opacity:1, y:0 }}>
            <div className="flex-none mt-0.5"><ImperialSeal size={26} /></div>
            <div className="rounded-sm" style={{ background:"#181512", border:"1px solid rgba(214,162,74,0.38)" }}>
              <Typing />
            </div>
          </motion.div>
        )}
      </div>

      {/* Suggestions */}
      <div className="relative z-10 px-5 py-3 flex gap-2 overflow-x-auto"
        style={{ border:"1px solid rgba(214,162,74,0.38)", scrollbarWidth:"none" }}>
        {SUGGESTED.map(s => (
          <motion.button key={s} onClick={() => send(s)}
            className="flex-none text-xs px-3 py-1.5 rounded-sm whitespace-nowrap"
            style={{ border:"1px solid rgba(214,162,74,0.38)", color:"#A69B88", background:"rgba(214,162,74,0.04)", fontFamily:"Jost,sans-serif" }}
            whileHover={{ borderColor:"rgba(214,162,74,0.38)", color:"#D6A24A", background:"rgba(214,162,74,0.09)" }}>
            {s}
          </motion.button>
        ))}
      </div>

      {/* Input */}
      <div className="relative z-10 px-5 py-4" style={{ border:"1px solid rgba(214,162,74,0.38)" }}>
        <div className="flex items-end gap-3 px-5 py-4 transition-all duration-300 focus-within:border-[#D6A24A] focus-within:shadow-[0_0_15px_rgba(214,162,74,0.15)]"
          style={{ border:"1px solid rgba(214,162,74,0.38)", background:"#1E1A17", transition:"all 0.3s ease" }}>
          <textarea value={input} rows={1}
            onChange={e => setInput(e.target.value)}
            onKeyDown={e => { if (e.key==="Enter"&&!e.shiftKey){ e.preventDefault(); send(input); } }}
            onInput={e => { const el=e.currentTarget; el.style.height="auto"; el.style.height=Math.min(el.scrollHeight,112)+"px"; }}
            placeholder="Ask about the Dune universe…"
            className="flex-1 bg-transparent resize-none outline-none placeholder:italic"
            style={{ color:"#FFF8E7", fontFamily:"EB Garamond,serif", fontSize:"1rem", caretColor:"#D6A24A" }} />
          <motion.button onClick={() => send(input)} disabled={!input.trim()||thinking}
            className="flex-none w-9 h-9 flex items-center justify-center"
            style={{ background:input.trim()?"rgba(214,162,74,0.88)":"rgba(214,162,74,0.1)", color:input.trim()?"#0C0B0A":"#A69B88" }}
            whileHover={input.trim() ? { scale:1.07, background:"rgba(214,162,74,1)" } : {}}
            whileTap={input.trim() ? { scale:0.93 } : {}}>
            <Send size={14} />
          </motion.button>
        </div>
        <p className="mt-2 text-center text-xs" style={{ color:"#2a1c10", fontFamily:"Jost,sans-serif" }}>
          Enter to send · Shift+Enter for new line
        </p>
      </div>
    </div>
  );
}

// ─── Section indicator dots ────────────────────────────────────────────────────
const NAV_IDS = ["home","lore","houses","factions","planets","timeline","chat"];

function SectionDots({ active }: { active: string }) {
  return (
    <div className="fixed right-6 top-1/2 -translate-y-1/2 z-40 hidden xl:flex flex-col gap-3">
      {NAV_IDS.map(id => (
        <button key={id} onClick={() => document.getElementById(id)?.scrollIntoView({ behavior:"smooth" })}
          className="w-1.5 h-1.5 rotate-45 transition-all duration-400"
          style={{ background: active===id ? "#D6A24A" : "rgba(214,162,74,0.22)",
            boxShadow: active===id ? "0 0 4px rgba(214,162,74,0.4)" : "none",
            transform: `rotate(45deg) scale(${active===id ? 1.5 : 1})` }} />
      ))}
    </div>
  );
}

// ═══════════════════════════════════════════════════════════════════════════════
export default function Landing() {
  const navigate = useNavigate();
  const [scrolled, setScrolled] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);
  const [activeNav, setActiveNav] = useState("home");
  const [isMuted, setIsMuted] = useState(true);
  const heroRef = useRef<HTMLElement>(null);
  const videoRef = useRef<HTMLVideoElement>(null);

  // Parallax for hero image layer
  const { scrollYProgress: heroP } = useScroll({ target: heroRef, offset: ["start start","end start"] });
  const heroImgY   = useTransform(heroP, [0,1], ["0%","28%"]);
  const heroTxtY   = useTransform(heroP, [0,1], ["0%","12%"]);
  const heroOpacity = useTransform(heroP, [0,0.6], [1,0]);

  // Active nav tracking via IntersectionObserver
  useEffect(() => {
    const obs = new IntersectionObserver(entries => {
      entries.forEach(e => { if (e.isIntersecting) setActiveNav(e.target.id); });
    }, { rootMargin:"-40% 0px -55% 0px" });
    NAV_IDS.forEach(id => { const el = document.getElementById(id); if (el) obs.observe(el); });
    return () => obs.disconnect();
  }, []);

  useEffect(() => {
    const h = () => setScrolled(window.scrollY > 60);
    window.addEventListener("scroll", h);
    return () => window.removeEventListener("scroll", h);
  }, []);

  const go = (id: string) => { document.getElementById(id)?.scrollIntoView({ behavior:"smooth" }); setMobileOpen(false); };

  const NAV_ITEMS = [
    { id:"home", label:"Home" },{ id:"lore", label:"Lore" },{ id:"houses", label:"Houses" },
    { id:"factions", label:"Factions" },{ id:"planets", label:"Planets" },
    { id:"timeline", label:"Timeline" },{ id:"chat", label:"Chat" },
  ];

  return (
    <div className="min-h-screen overflow-x-hidden" style={{ fontFamily:"Jost,sans-serif", color:"#FFF8E7" }}>
      <ScrollBar />
      <SectionDots active={activeNav} />

      {/* ── FIXED BACKGROUND MEDIA ── */}
      <div className="fixed inset-0 z-[-1] bg-[#0C0B0A]">
        {/* Universal Fallback Image */}
        <img src="/images/planets/arrakis.webp"
          alt="Vast desert dunes at golden hour" className="absolute inset-0 w-full h-full object-cover md:hidden" style={{ opacity: 0.7 }} />
        <video 
          ref={videoRef}
          src="/videos/background.webm"
          autoPlay 
          muted={isMuted} 
          playsInline
          onLoadedMetadata={(e) => {
            e.currentTarget.currentTime = 1;
          }}
          onTimeUpdate={(e) => {
            const vid = e.currentTarget;
            if (vid.duration && vid.currentTime >= vid.duration - 0.2) {
              vid.currentTime = 1;
              vid.play();
            }
          }}
          onEnded={(e) => {
            e.currentTarget.currentTime = 1;
            e.currentTarget.play();
          }}
          className="absolute inset-0 w-full h-full object-cover hidden md:block"
          style={{ opacity: 0.8 }}
        />
        {/* Atmosphere layers */}
        <div className="absolute inset-0" style={{ background:"linear-gradient(to bottom,rgba(17,17,17,0.3) 0%,rgba(17,17,17,0.0) 30%,rgba(17,17,17,0.2) 70%,rgba(12,11,10,0.85) 100%)" }} />
        <div className="absolute inset-0" style={{ background:"radial-gradient(ellipse 80% 55% at 50% 38%,rgba(214,162,74,0.04) 0%,transparent 70%)" }} />
        {/* Heat haze shimmer overlay */}
        <motion.div className="absolute inset-0 pointer-events-none"
          style={{ background:"linear-gradient(to top,rgba(214,162,74,0.02),transparent 40%)" }}
          animate={{ opacity:[0.4,0.9,0.4] }} transition={{ duration:5, repeat:Infinity, ease:"easeInOut" }} />
      </div>

      {/* Mute Toggle Button */}
      <div className="fixed bottom-6 right-6 z-[100] hidden md:block">
        <button 
          onClick={() => setIsMuted(!isMuted)}
          className="p-3 rounded-full bg-[#181512]/80 backdrop-blur-md transition-all group"
          style={{ border:"1px solid rgba(214,162,74,0.38)" }}
        >
          {isMuted ? (
            <VolumeX size={20} className="text-[#A69B88] group-hover:text-[#D6A24A]" />
          ) : (
            <Volume2 size={20} className="text-[#D6A24A] group-hover:text-[#F2C76B]" />
          )}
        </button>
      </div>

      {/* ── NAV ── */}
      <motion.header className="fixed top-0 inset-x-0 z-50"
        animate={{ background: scrolled ? "rgba(17,17,17,0.93)" : "transparent",
          backdropFilter: scrolled ? "blur(18px)" : "none",
          borderBottom: scrolled ? "1px solid rgba(214,162,74,0.1)" : "1px solid transparent" }}
        transition={{ duration: 0.5 }}>
        <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
          <button onClick={() => go("home")} className="flex items-center gap-3">
            <ImperialSeal size={30} />
            <div className="leading-none">
              <div className="tracking-[0.22em] uppercase font-semibold"
                style={{ fontFamily:"Cinzel,serif", color:"#D6A24A", fontSize:"0.76rem" }}>Omnius</div>
              <div className="tracking-[0.38em] uppercase" style={{ color:"#A69B88", fontSize:"0.56rem", marginTop:2 }}>Forbidden Intelligence</div>
            </div>
          </button>

          <nav className="hidden md:flex items-center gap-7">
            {NAV_ITEMS.map(item => (
              <button key={item.id} onClick={() => go(item.id)}
                className="relative text-xs tracking-[0.24em] uppercase transition-colors duration-300"
                style={{ color:activeNav===item.id ? "#D6A24A" : "#A69B88", fontFamily:"Jost,sans-serif" }}>
                {item.label}
                <motion.span className="absolute -bottom-0.5 left-0 h-px block"
                  style={{ background:"#D6A24A" }}
                  animate={{ width:activeNav===item.id ? "100%" : "0%" }}
                  transition={{ duration:0.35, ease:[0.22,1,0.36,1] }} />
              </button>
            ))}
            <Link to="/about"
              className="relative text-xs tracking-[0.24em] uppercase transition-colors duration-300 group hover:text-[#D6A24A]"
              style={{ color:"#A69B88", fontFamily:"Jost,sans-serif" }}>
              About
              <span className="absolute -bottom-0.5 left-0 h-px block w-0 group-hover:w-full transition-all duration-300"
                style={{ background:"#D6A24A" }} />
            </Link>
          </nav>

          <div className="hidden md:flex items-center gap-4">
            <motion.button onClick={() => navigate("/oracle")}
              className="flex items-center gap-2 px-5 py-2 text-xs tracking-[0.22em] uppercase"
              style={{ border:"1px solid rgba(214,162,74,0.38)", color:"#D6A24A", background:"rgba(214,162,74,0.05)", fontFamily:"Jost,sans-serif",
                clipPath:"polygon(10px 0%,100% 0%,calc(100% - 10px) 100%,0% 100%)" }}
              whileHover={{ background:"rgba(214,162,74,0.12)", borderColor:"rgba(214,162,74,0.38)" }}>
              <MessageSquare size={12} />Summon Omnius
            </motion.button>
          </div>

          <button className="md:hidden" style={{ color:"#D6A24A" }} onClick={() => setMobileOpen(!mobileOpen)}>
            {mobileOpen ? <X size={22}/> : <Menu size={22}/>}
          </button>
        </div>

        {mobileOpen && (
          <motion.div initial={{ opacity:0, height:0 }} animate={{ opacity:1, height:"auto" }} exit={{ opacity:0, height:0 }}
            className="md:hidden overflow-hidden" style={{ background:"#181512", border:"1px solid rgba(214,162,74,0.38)" }}>
            <div className="px-6 py-4 flex flex-col gap-0.5">
              {NAV_ITEMS.map(item => (
                <button key={item.id} onClick={() => go(item.id)}
                  className="text-left py-3 text-xs tracking-[0.3em] uppercase"
                  style={{ color:activeNav===item.id ? "#D6A24A" : "#A69B88", border:"1px solid rgba(214,162,74,0.38)" }}>
                  {item.label}
                </button>
              ))}
              <Link to="/about" className="text-left py-3 text-xs tracking-[0.3em] uppercase"
                style={{ color:"#A69B88", border:"1px solid rgba(214,162,74,0.38)" }}>
                About
              </Link>
            </div>
          </motion.div>
        )}
      </motion.header>

      {/* ── HERO ── */}
      <section ref={heroRef} id="home" className="relative h-screen min-h-[700px] flex flex-col items-center justify-end pb-12 overflow-hidden">
        <motion.div initial={{ opacity:0 }} animate={{ opacity:1 }} transition={{ delay: 1.5, duration: 2 }} className="flex flex-col items-center gap-3">
          <span className="text-[10px] tracking-[0.4em] uppercase text-[#A69B88]">Scroll</span>
          <ChevronDown size={24} className="text-[#D6A24A] animate-bounce opacity-60" />
        </motion.div>
      </section>

      {/* ── INTRO TEXT ── */}
      <section className="relative min-h-[80vh] flex items-center justify-center overflow-hidden pb-24">

        {/* Hero text — has its own lighter parallax */}
        <motion.div className="relative z-10 text-center max-w-4xl mx-auto px-6"
          style={{ y: heroTxtY, opacity: heroOpacity }}>
          <motion.div initial={{ opacity:0, y:18 }} animate={{ opacity:1, y:0 }} transition={{ duration:1.1, delay:0.3 }}
            className="flex items-center justify-center gap-4 mb-8">
            <div className="h-px w-14" style={{ background:"linear-gradient(to right,transparent,rgba(214,162,74,0.55))" }} />
            <ImperialSeal size={15} />
            <span className="text-xs tracking-[0.55em] uppercase" style={{ color:"#A69B88", fontFamily:"Jost" }}>The Forbidden Intelligence of Dune</span>
            <ImperialSeal size={15} />
            <div className="h-px w-14" style={{ background:"linear-gradient(to left,transparent,rgba(214,162,74,0.55))" }} />
          </motion.div>

          <motion.h1 initial={{ opacity:0, y:36 }} animate={{ opacity:1, y:0 }}
            transition={{ duration:1.3, delay:0.5, ease:[0.22,1,0.36,1] }}
            style={{ fontFamily:"Cinzel Decorative,serif", color:"#FFF8E7",
              fontSize:"clamp(2.8rem,8.5vw,6.5rem)", fontWeight:700, letterSpacing:"0.05em", lineHeight:1.06,
              textShadow:"0 0 30px rgba(214,162,74,0.2),0 4px 40px rgba(0,0,0,0.9)",
              marginBottom:"1.4rem" }}>
            Omnius
          </motion.h1>

          <motion.p initial={{ opacity:0, y:20 }} animate={{ opacity:1, y:0 }} transition={{ duration:1, delay:0.85 }}
            className="max-w-2xl mx-auto leading-loose mb-14"
            style={{ fontFamily:"EB Garamond,serif", color:"#D8C8A6", fontSize:"1.2rem", fontStyle:"italic" }}>
            Explore the lore, Great Houses, factions, planets, and history of Arrakis—the desert planet that holds the fate of the known universe—through Omnius, the forbidden machine consciousness preserving the chronicles of the Imperium.
          </motion.p>

          <motion.div initial={{ opacity:0, y:18 }} animate={{ opacity:1, y:0 }} transition={{ duration:0.9, delay:1.1 }}
            className="flex flex-col sm:flex-row gap-4 justify-center">
            <motion.button onClick={() => navigate("/oracle")}
              className="px-12 py-4 text-sm tracking-[0.28em] uppercase font-semibold"
              style={{ fontFamily:"Jost,sans-serif", background:"#C68835", color:"#0C0B0A", boxShadow:"0 0 20px rgba(198,136,53,0.15)",
                clipPath:"polygon(14px 0%,100% 0%,calc(100% - 14px) 100%,0% 100%)" }}
              whileHover={{ background:"#D6A24A", boxShadow:"0 0 25px rgba(214,162,74,0.25)", y:-2 }}
              whileTap={{ scale:0.97 }}>
              Begin the Journey
            </motion.button>
            <motion.button onClick={() => go("houses")}
              className="px-12 py-4 text-sm tracking-[0.28em] uppercase"
              style={{ fontFamily:"Jost,sans-serif", border:"1px solid #D6A24A", color:"#FFF8E7", background:"transparent",
                clipPath:"polygon(14px 0%,100% 0%,calc(100% - 14px) 100%,0% 100%)" }}
              whileHover={{ background:"rgba(214,162,74,0.08)", borderColor:"#F2C76B", boxShadow:"0 0 15px rgba(214,162,74,0.15)", y:-2 }}
              whileTap={{ scale:0.97 }}>
              Explore Lore
            </motion.button>
          </motion.div>
        </motion.div>

        <motion.button className="absolute bottom-10 left-1/2 -translate-x-1/2 flex flex-col items-center gap-1.5"
          onClick={() => go("lore")}
          animate={{ y:[0,8,0] }} transition={{ duration:2.3, repeat:Infinity, ease:"easeInOut" }}>
          <span className="text-xs tracking-[0.45em] uppercase" style={{ color:"#3a2818" }}>Descend</span>
          <ChevronDown size={14} style={{ color:"#D6A24A", opacity:0.55 }} />
        </motion.button>
      </section>

      <div className="relative z-10 bg-[#0C0B0A]">
        {/* Soft edge blending into the video */}
        <div className="absolute -top-32 left-0 right-0 h-32 bg-gradient-to-t from-[#0C0B0A] to-transparent pointer-events-none" />

      {/* ── LORE ── */}
      <CinemaSection id="lore" className="py-28 px-6">
        <div className="max-w-6xl mx-auto">
          <SectionHdr eyebrow="Sacred Texts" title="The Lore of Arrakis"
            subtitle="Three pillars upon which the mythology of Dune is built — the spice, the discipline, and the god that moves beneath the sand."
            Icon={Wind} />
          <StaggerGrid className="grid grid-cols-1 md:grid-cols-3 gap-5">
            {LORE.map(p => (
              <SCard key={p.title}>
                <motion.div className="relative p-7 rounded-sm h-full flex flex-col"
                  style={{ background:"#181512", border:"1px solid rgba(214,162,74,0.38)" }}
                  whileHover={{ borderColor:"rgba(214,162,74,0.38)", boxShadow:"0 0 35px rgba(214,162,74,0.07)", y:-4 }}
                  transition={{ duration:0.35 }}>
                  <Corners />
                  <div className="w-11 h-11 flex items-center justify-center text-xl mb-5 shrink-0"
                    style={{ border:"1px solid rgba(214,162,74,0.38)", color:"#D6A24A" }}>{p.icon}</div>
                  <h3 className="font-semibold mb-3 shrink-0" style={{ fontFamily:"Cinzel,serif", color:"#FFF8E7", letterSpacing:"0.05em", fontSize:"1rem" }}>{p.title}</h3>
                  <p className="text-sm italic mb-4 shrink-0" style={{ color:"#D6A24A", fontFamily:"EB Garamond,serif", fontSize:"1rem", opacity:0.78 }}>"{p.quote}"</p>
                  <p className="text-sm leading-relaxed flex-grow" style={{ color:"#A69B88" }}>{p.body}</p>
                </motion.div>
              </SCard>
            ))}
          </StaggerGrid>
        </div>
      </CinemaSection>

      {/* ── HOUSES ── */}
      <CinemaSection id="houses" className="py-28 px-6"
        bg="linear-gradient(180deg,transparent,rgba(17,17,17,0.65) 12%,rgba(17,17,17,0.65) 88%,transparent)">
        <div className="max-w-7xl mx-auto">
          <SectionHdr eyebrow="Landsraad Registry" title="Great Houses"
            subtitle="The noble families whose ambitions, alliances, and betrayals shape the fate of the Imperium across ten thousand years."
            Icon={Users} />
          <StaggerGrid className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5">
            {HOUSES.map(h => (
              <SCard key={h.name}>
                <motion.div className="relative p-7 rounded-sm h-full flex flex-col"
                  style={{ background:h.bg, border:`1px solid ${h.bc}` }}
                  whileHover={{ y:-5, boxShadow:`0 18px 50px rgba(0,0,0,0.55),0 0 32px ${h.accent}1a`, borderColor:`${h.accent}55` }}
                  transition={{ duration:0.35 }}>
                  <Corners c={`${h.accent}45`} />
                  <div className="flex items-start justify-between mb-5 shrink-0">
                    <div className="w-11 h-11 flex items-center justify-center text-xl"
                      style={{ border:`1px solid ${h.accent}40`, color:h.accent }}>{h.glyph}</div>
                    <div className="text-xs tracking-[0.3em] uppercase" style={{ color:h.accent, opacity:0.65, fontFamily:"Jost,sans-serif" }}>{h.world}</div>
                  </div>
                  <h3 className="font-semibold mb-1.5 shrink-0" style={{ fontFamily:"Cinzel,serif", color:"#FFF8E7", letterSpacing:"0.05em", fontSize:"0.96rem" }}>{h.name}</h3>
                  <p className="text-sm italic mb-4 shrink-0" style={{ color:h.accent, fontFamily:"EB Garamond,serif", fontSize:"0.96rem", opacity:0.75 }}>"{h.motto}"</p>
                  <p className="text-sm leading-relaxed flex-grow" style={{ color:"#A69B88" }}>{h.desc}</p>
                </motion.div>
              </SCard>
            ))}
          </StaggerGrid>
        </div>
      </CinemaSection>

      {/* ── FACTIONS ── */}
      <CinemaSection id="factions" className="py-28 px-6">
        <div className="max-w-7xl mx-auto">
          <SectionHdr eyebrow="Powers of the Imperium" title="Factions"
            subtitle="Hidden powers that shape history from the shadows — orders, guilds, and peoples whose influence transcends any single House."
            Icon={Users} />
          <StaggerGrid className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
            {FACTIONS.map(f => (
              <SCard key={f.name}>
                <motion.div className="p-6 rounded-sm h-full flex flex-col"
                  style={{ background:"rgba(17,17,17,0.78)", border:"1px solid rgba(214,162,74,0.38)", backdropFilter:"blur(8px)" }}
                  whileHover={{ borderColor:"rgba(214,162,74,0.38)", background:"rgba(24,24,24,0.92)", y:-3 }}
                  transition={{ duration:0.3 }}>
                  <div className="w-10 h-10 flex items-center justify-center text-xl mb-5 shrink-0"
                    style={{ border:"1px solid rgba(214,162,74,0.38)", color:"#D6A24A" }}>{f.sigil}</div>
                  <h3 className="font-semibold mb-1 shrink-0" style={{ fontFamily:"Cinzel,serif", color:"#FFF8E7", letterSpacing:"0.04em", fontSize:"0.95rem" }}>{f.name}</h3>
                  <div className="text-xs mb-3 tracking-[0.22em] uppercase shrink-0" style={{ color:"#D6A24A", opacity:0.58, fontFamily:"Jost,sans-serif" }}>{f.trait}</div>
                  <p className="text-sm leading-relaxed flex-grow" style={{ color:"#A69B88" }}>{f.desc}</p>
                </motion.div>
              </SCard>
            ))}
          </StaggerGrid>
        </div>
      </CinemaSection>

      {/* ── PLANETS ── */}
      <CinemaSection id="planets" className="py-28 px-6"
        bg="linear-gradient(180deg,transparent,rgba(17,17,17,0.6) 12%,rgba(17,17,17,0.6) 88%,transparent)">
        <div className="max-w-7xl mx-auto">
          <SectionHdr eyebrow="Known Worlds" title="Planets"
            subtitle="Worlds of extreme contrast — from ocean paradise to burning desert, verdant farmland to industrial nightmare."
            Icon={Globe} />
          <StaggerGrid className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
            {PLANETS.map(pl => (
              <SCard key={pl.name}>
                <motion.div className="relative overflow-hidden rounded-sm h-full flex flex-col"
                  style={{ border:"1px solid rgba(214,162,74,0.38)" }}
                  whileHover={{ borderColor:"rgba(214,162,74,0.38)", y:-4 }}
                  transition={{ duration:0.35 }}>
                  <div className="relative h-44 overflow-hidden shrink-0" style={{ background:"#080504" }}>
                    <motion.img
                      src={pl.img}
                      alt={pl.name} className="w-full h-full object-cover" style={{ opacity:0.42 }}
                      whileHover={{ scale:1.07, opacity:0.55 }} transition={{ duration:0.7 }} />
                    <div className="absolute inset-0"
                      style={{ background:`linear-gradient(to top,rgba(17,17,17,1) 0%,rgba(17,17,17,0.18) 55%,${pl.tint} 100%)` }} />
                    <div className="absolute bottom-0 left-0 p-4">
                      <div className="text-xs tracking-[0.4em] uppercase mb-0.5" style={{ color:"#A69B88", fontFamily:"Jost" }}>{pl.alias}</div>
                      <h3 style={{ fontFamily:"Cinzel,serif", color:"#FFF8E7", letterSpacing:"0.06em", fontSize:"1.1rem", fontWeight:600 }}>{pl.name}</h3>
                    </div>
                  </div>
                  <div className="p-5 flex flex-col flex-grow" style={{ background:"rgba(17,17,17,0.94)" }}>
                    <div className="mb-3 shrink-0">
                      <div className="text-xs tracking-[0.2em] uppercase mb-0.5" style={{ color:"#D6A24A", opacity:0.6, fontFamily:"Jost" }}>{pl.climate}</div>
                      <div className="text-xs" style={{ color:"#3a2818" }}>{pl.feature}</div>
                    </div>
                    <p className="text-sm leading-relaxed flex-grow" style={{ color:"#A69B88" }}>{pl.desc}</p>
                  </div>
                </motion.div>
              </SCard>
            ))}
          </StaggerGrid>
        </div>
      </CinemaSection>

      {/* ── TIMELINE ── */}
      <CinemaSection id="timeline" className="py-28 px-6">
        <div className="max-w-4xl mx-auto">
          <SectionHdr eyebrow="Imperial Reckoning" title="Timeline"
            subtitle="Ten thousand years of human civilisation, recorded in the annals of the Imperial Archive."
            Icon={Clock} />
          <div className="relative">
            {/* Spine */}
            <div className="absolute left-1/2 -translate-x-1/2 top-0 bottom-0 w-px hidden md:block"
              style={{ background:"linear-gradient(to bottom,transparent,rgba(214,162,74,0.22) 8%,rgba(214,162,74,0.22) 92%,transparent)" }} />
            <div className="flex flex-col gap-10">
              {TIMELINE.map((evt, i) => (
                <motion.div key={evt.year}
                  className={`flex gap-0 items-center ${i%2===0 ? "md:flex-row" : "md:flex-row-reverse"}`}
                  initial={{ opacity:0, x: i%2===0 ? -40 : 40 }}
                  whileInView={{ opacity:1, x:0 }}
                  viewport={{ once:true, margin:"-60px" }}
                  transition={{ duration:0.75, delay:i*0.06, ease:[0.22,1,0.36,1] }}>
                  <div className={`flex-1 ${i%2===0 ? "md:pr-14 md:text-right" : "md:pl-14"}`}>
                    <motion.div className="inline-block text-left px-5 py-4 rounded-sm"
                      style={{ background:"#181512", border:"1px solid rgba(214,162,74,0.38)", backdropFilter:"blur(8px)" }}
                      whileHover={{ borderColor:"rgba(214,162,74,0.38)", boxShadow:"0 0 24px rgba(214,162,74,0.07)" }}>
                      <div className="text-xs tracking-[0.36em] uppercase mb-1" style={{ color:"#D6A24A", fontFamily:"Jost" }}>{evt.year}</div>
                      <div className="font-semibold mb-2" style={{ fontFamily:"Cinzel,serif", color:"#FFF8E7", fontSize:"0.9rem", letterSpacing:"0.04em" }}>{evt.event}</div>
                      <div className="text-sm leading-relaxed" style={{ color:"#A69B88" }}>{evt.desc}</div>
                    </motion.div>
                  </div>
                  <div className="hidden md:flex w-0 items-center justify-center" style={{ zIndex:1 }}>
                    <motion.div className="w-3 h-3 rotate-45" style={{ background:"#D6A24A", boxShadow:"0 0 8px rgba(214,162,74,0.4)", flexShrink:0 }}
                      whileHover={{ scale:1.6, boxShadow:"0 0 12px rgba(214,162,74,0.6)" }} />
                  </div>
                  <div className="flex-1 hidden md:block" />
                </motion.div>
              ))}
            </div>
          </div>
        </div>
      </CinemaSection>

      {/* ── CHAT ── */}
      <CinemaSection id="chat" className="py-28 px-6"
        bg="linear-gradient(180deg,transparent,rgba(12,8,3,0.75) 12%,rgba(12,8,3,0.75) 88%,transparent)">
        <div className="max-w-3xl mx-auto">
          <SectionHdr eyebrow="Knowledge Chamber" title="Summon Omnius"
            subtitle="The Archive holds all knowledge of the Dune universe — ask of the Great Houses, the spice, the prophecies, or the ancient wars."
            Icon={Scroll} />
          <Chat />
        </div>
      </CinemaSection>

      {/* ── FOOTER ── */}
      <footer className="pt-16 pb-12 px-6" style={{ border:"1px solid rgba(214,162,74,0.38)" }}>
        <div className="max-w-7xl mx-auto text-center">
          <div className="flex justify-center mb-5"><ImperialSeal size={42} spin /></div>
          <div className="text-xs tracking-[0.42em] uppercase mb-3"
            style={{ fontFamily:"Cinzel,serif", color:"#D6A24A", opacity:0.8 }}>Omnius</div>
          <p className="text-sm italic mb-8 max-w-md mx-auto"
            style={{ color:"#A69B88", fontFamily:"EB Garamond,serif", fontSize:"1.05rem" }}>
            "I must not fear. Fear is the mind-killer. Fear is the little-death that brings total obliteration."
          </p>
          <Divider />
          <div className="flex flex-wrap justify-center gap-6 mt-8">
            {NAV_IDS.map(id => (
              <button key={id} onClick={() => go(id)}
                className="text-xs tracking-[0.3em] uppercase transition-colors duration-200"
                style={{ color:"#A69B88", fontFamily:"Jost,sans-serif" }}
                onMouseEnter={e => ((e.currentTarget as HTMLButtonElement).style.color="#D6A24A")}
                onMouseLeave={e => ((e.currentTarget as HTMLButtonElement).style.color="#A69B88")}>
                {id}
              </button>
            ))}
          </div>
          <p className="mt-8 text-xs" style={{ color:"#A69B88", opacity: 0.6 }}>An archive of Arrakis. For the love of Dune.</p>
        </div>
      </footer>
      </div>
    </div>
  );
}
