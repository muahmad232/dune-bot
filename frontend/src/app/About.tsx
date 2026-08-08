import { useRef } from 'react';
import { motion, useScroll, useTransform, useSpring, useInView } from 'motion/react';
import { Link, useNavigate } from 'react-router';
import { Code, Video, BookOpen, Radio, Waves, MessageCircle, Cpu, ChevronDown, MessageSquare } from 'lucide-react';
import ImperialSeal from './ImperialSeal';

// ─── Data ─────────────────────────────────────────────────────────────────────
const PROCESS = [
  {
    icon: Radio,
    eyebrow: 'I · The Thumper',
    title: 'You Speak the Question',
    body: "A question is sent into the deep — a plea, a curiosity, a challenge to the Imperium's history. Every query is the first vibration in the sand.",
  },
  {
    icon: Waves,
    eyebrow: 'II · The Deep Search',
    title: 'The Archive Stirs',
    body: "Omnius reads the tremor and moves through a vector archive built from Herbert's novels and the wider Dune canon, surfacing the exact passages that answer the call.",
  },
  {
    icon: MessageCircle,
    eyebrow: 'III · The Telling',
    title: 'A Voice Answers',
    body: 'A Large Language Model weaves the retrieved fragments into a single, grounded reply — spoken in character, rooted in canon, never invented from thin air.',
  },
];

const STATS = [
  { value: '6+',       label: 'Novels Indexed' },
  { value: '10,000+', label: 'Passages Embedded' },
  { value: '20,000',  label: 'Years of Lore' },
  { value: '∞',       label: 'Questions Awaiting' },
];

const CREDITS = [
  {
    icon: Code,
    title: 'Development & Design',
    body: <>Engineered, designed, and brought into existence by <strong className="text-[#D6A24A] font-normal">Muhammad Ahmad</strong>. Built from sand and code.</>,
  },
  {
    icon: Video,
    title: 'Cinematic Video Assets',
    body: <>Background footage and atmospheric cinematics credited to the <a href="https://www.youtube.com/@AmazingShots" target="_blank" rel="noopener noreferrer" className="text-[#D6A24A] underline decoration-[#D6A24A]/40 hover:text-[#F2C76B] transition-colors">Amazing Shots</a> YouTube channel.</>,
  },
  {
    icon: BookOpen,
    title: 'The Literary Universe',
    body: <>Dune and all its characters are the creation of <strong className="text-[#D6A24A] font-normal">Frank Herbert</strong>. All respective rights belong to the Herbert Limited Partnership.</>,
  },
];

const STACK = [
  { label: 'React + Vite', desc: 'Frontend framework' },
  { label: 'RAG Pipeline', desc: 'Retrieval-Augmented Generation' },
  { label: 'Vector Database', desc: 'Supabase pgvector' },
  { label: 'LLM via Groq', desc: 'Llama 3 · Context-grounded' },
  { label: 'FastAPI', desc: 'Python backend' },
  { label: 'Voice Chat', desc: 'LiveKit' },
];

// ─── Helpers ──────────────────────────────────────────────────────────────────
function Divider({ label }: { label?: string }) {
  return (
    <div className="flex items-center gap-5 my-4">
      <div className="flex-1 h-px" style={{ background: 'linear-gradient(to right,transparent,rgba(214,162,74,0.32))' }} />
      <div className="flex items-center gap-2">
        <div className="w-1.5 h-1.5 rotate-45" style={{ background: 'rgba(214,162,74,0.55)' }} />
        {label && <span className="text-[10px] tracking-[0.5em] uppercase text-[#A69B88] font-jost">{label}</span>}
        <div className="w-1.5 h-1.5 rotate-45" style={{ background: 'rgba(214,162,74,0.55)' }} />
      </div>
      <div className="flex-1 h-px" style={{ background: 'linear-gradient(to left,transparent,rgba(214,162,74,0.32))' }} />
    </div>
  );
}

function Corners({ accent = 'rgba(214,162,74,0.35)' }: { accent?: string }) {
  return (
    <>
      <div className="absolute top-0 left-0 w-7 h-7 border-t-2 border-l-2 transition-colors duration-500 group-hover:border-[#D6A24A]" style={{ borderColor: accent }} />
      <div className="absolute top-0 right-0 w-7 h-7 border-t-2 border-r-2 transition-colors duration-500 group-hover:border-[#D6A24A]" style={{ borderColor: accent }} />
      <div className="absolute bottom-0 left-0 w-7 h-7 border-b-2 border-l-2 transition-colors duration-500 group-hover:border-[#D6A24A]" style={{ borderColor: accent }} />
      <div className="absolute bottom-0 right-0 w-7 h-7 border-b-2 border-r-2 transition-colors duration-500 group-hover:border-[#D6A24A]" style={{ borderColor: accent }} />
    </>
  );
}

function InviewFade({ children, delay = 0, className = '' }: { children: React.ReactNode; delay?: number; className?: string }) {
  const ref = useRef(null);
  const inView = useInView(ref, { once: true, margin: '-60px' });
  return (
    <motion.div
      ref={ref}
      initial={{ opacity: 0, y: 36 }}
      animate={inView ? { opacity: 1, y: 0 } : {}}
      transition={{ duration: 0.85, delay, ease: [0.22, 1, 0.36, 1] }}
      className={className}
    >
      {children}
    </motion.div>
  );
}

// ═══════════════════════════════════════════════════════════════════════════════
export default function About() {
  const navigate = useNavigate();
  const heroRef = useRef<HTMLElement>(null);
  const { scrollYProgress: heroP } = useScroll({ target: heroRef, offset: ['start start', 'end start'] });
  const heroTxtY   = useTransform(heroP, [0, 1], ['0%', '18%']);
  const heroOpacity = useTransform(heroP, [0, 0.7], [1, 0]);

  return (
    <div className="min-h-screen bg-[#0C0B0A] text-[#FFF8E7] overflow-x-hidden" style={{ fontFamily: 'Jost,sans-serif' }}>

      {/* ── FIXED BACKGROUND ── */}
      <div className="fixed inset-0 z-[-1] bg-[#0C0B0A]">
        <div
          className="absolute inset-0 bg-cover bg-center bg-no-repeat"
          style={{ backgroundImage: 'url(/images/planets/arrakis.webp)', opacity: 0.22 }}
        />
        <div className="absolute inset-0" style={{ background: 'linear-gradient(to bottom, rgba(12,11,10,0.5) 0%, rgba(12,11,10,0.15) 30%, rgba(12,11,10,0.7) 70%, #0C0B0A 100%)' }} />
        <div className="absolute inset-0 pointer-events-none opacity-40 mix-blend-multiply"
          style={{ background: 'radial-gradient(circle, transparent 20%, #000 120%)' }} />
        {/* grain */}
        <div className="absolute inset-0 pointer-events-none opacity-[0.025]"
          style={{ backgroundImage: 'url("data:image/svg+xml,%3Csvg viewBox=%220 0 200 200%22 xmlns=%22http://www.w3.org/2000/svg%22%3E%3Cfilter id=%22n%22%3E%3CfeTurbulence type=%22fractalNoise%22 baseFrequency=%220.65%22 numOctaves=%223%22 stitchTiles=%22stitch%22/%3E%3C/filter%3E%3Crect width=%22100%25%22 height=%22100%25%22 filter=%22url(%23n)%22/%3E%3C/svg%3E")' }} />
        {/* scan lines */}
        <div className="absolute inset-0 pointer-events-none opacity-[0.025] mix-blend-overlay"
          style={{ backgroundImage: 'repeating-linear-gradient(to bottom, transparent, transparent 2px, #fff 2px, #fff 4px)', backgroundSize: '100% 4px' }} />
        {/* amber pulse glow */}
        <motion.div
          className="absolute inset-0 pointer-events-none mix-blend-screen"
          animate={{ opacity: [0.06, 0.13, 0.06] }} transition={{ duration: 6, repeat: Infinity, ease: 'easeInOut' }}
          style={{ backgroundImage: 'radial-gradient(circle at 50% 30%, rgba(214,162,74,0.5) 0%, transparent 60%)' }}
        />
      </div>

      {/* ── FIXED NAV ── */}
      <nav className="fixed top-0 inset-x-0 z-50 flex items-center justify-between px-6 sm:px-10 py-5 bg-[#0C0B0A]/70 backdrop-blur-xl border-b border-[#D6A24A]/10">
        <Link to="/" className="flex items-center gap-3 group">
          <div className="group-hover:scale-110 transition-transform duration-500">
            <ImperialSeal size={28} spin={true} />
          </div>
          <div className="leading-none">
            <div className="text-[0.7rem] tracking-[0.22em] uppercase font-semibold text-[#D6A24A] group-hover:text-[#F2C76B] transition-colors" style={{ fontFamily: 'Cinzel,serif' }}>Omnius</div>
            <div className="text-[0.52rem] tracking-[0.35em] uppercase text-[#A69B88] mt-0.5 hidden sm:block">Forbidden Intelligence</div>
          </div>
        </Link>

        <div className="flex items-center gap-4">
          <Link to="/" className="hidden sm:block text-[10px] tracking-[0.3em] uppercase text-[#A69B88] hover:text-[#D6A24A] transition-colors">Home</Link>
          <motion.button
            onClick={() => navigate('/oracle')}
            className="flex items-center gap-2 px-4 sm:px-5 py-2 text-[10px] sm:text-xs tracking-[0.22em] uppercase text-[#D6A24A]"
            style={{ border: '1px solid rgba(214,162,74,0.38)', background: 'rgba(214,162,74,0.05)', clipPath: 'polygon(10px 0%,100% 0%,calc(100% - 10px) 100%,0% 100%)' }}
            whileHover={{ background: 'rgba(214,162,74,0.12)' }}
          >
            <MessageSquare size={12} />Summon Omnius
          </motion.button>
        </div>
      </nav>

      {/* ── HERO ── */}
      <section ref={heroRef} className="relative min-h-screen flex flex-col items-center justify-center text-center px-6 overflow-hidden">
        <motion.div style={{ y: heroTxtY, opacity: heroOpacity }} className="flex flex-col items-center">

          <motion.div
            initial={{ opacity: 0, scale: 0.8 }} animate={{ opacity: 1, scale: 1 }}
            transition={{ duration: 1.2, delay: 0.2, ease: [0.22, 1, 0.36, 1] }}
            className="relative mb-10 group"
          >
            <motion.div
              className="absolute inset-0 bg-[#D6A24A] rounded-full blur-3xl"
              animate={{ opacity: [0.15, 0.3, 0.15], scale: [1, 1.2, 1] }}
              transition={{ duration: 4, repeat: Infinity, ease: 'easeInOut' }}
            />
            <ImperialSeal size={100} spin={true} />
          </motion.div>

          <motion.div
            initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.9, delay: 0.5 }}
            className="flex items-center gap-4 mb-8"
          >
            <div className="h-px w-16 sm:w-24" style={{ background: 'linear-gradient(to right, transparent, rgba(214,162,74,0.6))' }} />
            <ImperialSeal size={12} spin={false} />
            <span className="text-[10px] sm:text-xs tracking-[0.5em] uppercase text-[#A69B88]">The Forbidden Intelligence of Dune</span>
            <ImperialSeal size={12} spin={false} />
            <div className="h-px w-16 sm:w-24" style={{ background: 'linear-gradient(to left, transparent, rgba(214,162,74,0.6))' }} />
          </motion.div>

          <motion.h1
            initial={{ opacity: 0, y: 36 }} animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 1.3, delay: 0.6, ease: [0.22, 1, 0.36, 1] }}
            style={{
              fontFamily: 'Cinzel Decorative,serif',
              color: '#FFF8E7',
              fontSize: 'clamp(2rem, 5.5vw, 4rem)',
              fontWeight: 700,
              letterSpacing: '0.06em',
              lineHeight: 1.08,
              textShadow: '0 0 40px rgba(214,162,74,0.18), 0 4px 60px rgba(0,0,0,0.9)',
              marginBottom: '1.5rem',
            }}
          >
            Omnius
          </motion.h1>

          <motion.p
            initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 1, delay: 0.9 }}
            className="max-w-2xl mx-auto leading-loose mb-4"
            style={{ fontFamily: 'EB Garamond,serif', color: '#D8C8A6', fontSize: 'clamp(0.95rem, 1.5vw, 1.1rem)', fontStyle: 'italic' }}
          >
            "A beginning is the time for taking the most delicate care that the balances are correct."
          </motion.p>

          <motion.p
            initial={{ opacity: 0 }} animate={{ opacity: 1 }}
            transition={{ duration: 1, delay: 1.1 }}
            className="text-[10px] sm:text-xs tracking-[0.4em] uppercase text-[#A69B88]/70 mb-16"
          >
            — The Lady Jessica, Princess in Waiting
          </motion.p>

          <motion.div
            initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.9, delay: 1.3 }}
            className="flex flex-col sm:flex-row gap-4"
          >
            <motion.button
              onClick={() => navigate('/oracle')}
              className="px-12 py-4 text-xs sm:text-sm tracking-[0.28em] uppercase font-semibold"
              style={{ fontFamily: 'Jost,sans-serif', background: '#C68835', color: '#0C0B0A', clipPath: 'polygon(14px 0%,100% 0%,calc(100% - 14px) 100%,0% 100%)', boxShadow: '0 0 25px rgba(198,136,53,0.18)' }}
              whileHover={{ background: '#D6A24A', boxShadow: '0 0 35px rgba(214,162,74,0.28)', y: -2 }}
              whileTap={{ scale: 0.97 }}
            >
              Enter the Oracle
            </motion.button>
            <motion.button
              onClick={() => { document.getElementById('project')?.scrollIntoView({ behavior: 'smooth' }); }}
              className="px-12 py-4 text-xs sm:text-sm tracking-[0.28em] uppercase"
              style={{ fontFamily: 'Jost,sans-serif', border: '1px solid rgba(214,162,74,0.45)', color: '#FFF8E7', background: 'transparent', clipPath: 'polygon(14px 0%,100% 0%,calc(100% - 14px) 100%,0% 100%)' }}
              whileHover={{ background: 'rgba(214,162,74,0.08)', borderColor: '#D6A24A', y: -2 }}
              whileTap={{ scale: 0.97 }}
            >
              Descend Further
            </motion.button>
          </motion.div>
        </motion.div>

        {/* Scroll cue */}
        <motion.div
          className="absolute bottom-10 left-1/2 -translate-x-1/2 flex flex-col items-center gap-2"
          animate={{ y: [0, 8, 0] }} transition={{ duration: 2.5, repeat: Infinity, ease: 'easeInOut' }}
          initial={{ opacity: 0 }} whileInView={{ opacity: 1 }}
        >
          <span className="text-[9px] tracking-[0.45em] uppercase text-[#A69B88]/50">Scroll</span>
          <ChevronDown size={16} className="text-[#D6A24A] opacity-50" />
        </motion.div>
      </section>

      {/* ── CONTENT BODY ── */}
      <div className="relative z-10 bg-[#0C0B0A]">
        <div className="absolute -top-32 left-0 right-0 h-32 bg-gradient-to-t from-[#0C0B0A] to-transparent pointer-events-none" />

        {/* ── THE PROJECT ── */}
        <section id="project" className="py-28 px-6">
          <div className="max-w-6xl mx-auto">
            <InviewFade className="text-center mb-20">
              <div className="flex items-center justify-center gap-4 mb-6">
                <div className="h-px w-12" style={{ background: 'linear-gradient(to right, transparent, rgba(214,162,74,0.5))' }} />
                <ImperialSeal size={12} />
                <span className="text-[10px] tracking-[0.5em] uppercase text-[#A69B88]">Sacred Records</span>
                <ImperialSeal size={12} />
                <div className="h-px w-12" style={{ background: 'linear-gradient(to left, transparent, rgba(214,162,74,0.5))' }} />
              </div>
              <h2 className="text-2xl sm:text-3xl font-semibold mb-6"
                style={{ fontFamily: 'Cinzel,serif', color: '#FFF8E7', letterSpacing: '0.07em', textShadow: '0 0 20px rgba(214,162,74,0.1)' }}>
                The Project
              </h2>
              <Divider />
            </InviewFade>

            <InviewFade delay={0.1}>
              <div className="relative group p-10 sm:p-16 bg-[#181512]/80 backdrop-blur-sm border border-[#D6A24A]/20 shadow-[0_20px_60px_rgba(0,0,0,0.6)] overflow-hidden mb-6">
                <Corners />
                {/* inner ambient glow */}
                <div className="absolute inset-0 pointer-events-none opacity-0 group-hover:opacity-100 transition-opacity duration-700"
                  style={{ background: 'radial-gradient(ellipse at 50% 0%, rgba(214,162,74,0.04) 0%, transparent 60%)' }} />

                <p className="relative z-10 leading-loose text-[#D8C8A6]"
                  style={{ fontFamily: 'EB Garamond,serif', fontSize: 'clamp(0.95rem, 1.5vw, 1.1rem)' }}>
                  Omnius is an interactive AI experience set within the Dune universe. Powered by{' '}
                  <strong className="text-[#D6A24A] font-normal">Retrieval-Augmented Generation (RAG)</strong>{' '}
                  and advanced Large Language Models, it serves as a vast repository of Dune lore, historical records, and thematic analysis — every answer traced back to the canon it came from.
                </p>
              </div>
            </InviewFade>

            <InviewFade delay={0.2}>
              <div className="relative group p-10 sm:p-16 bg-[#181512]/50 border border-[#D6A24A]/10 shadow-[0_10px_40px_rgba(0,0,0,0.4)] overflow-hidden">
                <Corners accent="rgba(214,162,74,0.18)" />
                <p className="relative z-10 leading-loose text-[#A69B88]"
                  style={{ fontFamily: 'EB Garamond,serif', fontSize: 'clamp(0.9rem, 1.5vw, 1.05rem)' }}>
                  By blending a custom vector database of Herbert's novels and the wider Dune wiki with a specialized AI persona, Omnius allows users to explore the Imperium in a conversational and deeply immersive format — spoken in character, grounded in canon, never invented from thin air.
                </p>
              </div>
            </InviewFade>
          </div>
        </section>

        {/* ── STATS ── */}
        <section className="py-12 px-6">
          <div className="max-w-6xl mx-auto">
            <InviewFade>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-px bg-[#D6A24A]/10 border border-[#D6A24A]/10 overflow-hidden">
                {STATS.map((s) => (
                  <div key={s.label} className="bg-[#0C0B0A] group hover:bg-[#181512] transition-colors duration-300 px-8 py-12 text-center">
                    <div className="text-3xl sm:text-4xl font-semibold text-[#D6A24A] mb-3 group-hover:text-[#F2C76B] transition-colors"
                      style={{ fontFamily: 'Cinzel,serif', textShadow: '0 0 20px rgba(214,162,74,0.15)' }}>
                      {s.value}
                    </div>
                    <div className="text-[10px] sm:text-xs uppercase tracking-[0.22em] text-[#A69B88]">{s.label}</div>
                  </div>
                ))}
              </div>
            </InviewFade>
          </div>
        </section>

        {/* ── HOW IT WORKS ── */}
        <section className="py-28 px-6">
          <div className="max-w-6xl mx-auto">
            <InviewFade className="text-center mb-20">
              <div className="flex items-center justify-center gap-4 mb-6">
                <div className="h-px w-12" style={{ background: 'linear-gradient(to right, transparent, rgba(214,162,74,0.5))' }} />
                <ImperialSeal size={12} />
                <span className="text-[10px] tracking-[0.5em] uppercase text-[#A69B88]">The Mechanism</span>
                <ImperialSeal size={12} />
                <div className="h-px w-12" style={{ background: 'linear-gradient(to left, transparent, rgba(214,162,74,0.5))' }} />
              </div>
              <h2 className="text-3xl sm:text-4xl font-semibold mb-4"
                style={{ fontFamily: 'Cinzel,serif', color: '#FFF8E7', letterSpacing: '0.07em', textShadow: '0 0 20px rgba(214,162,74,0.1)' }}>
                Every Answer Begins as a Tremor
              </h2>
              <p className="max-w-xl mx-auto text-[#A69B88] text-sm italic leading-loose"
                style={{ fontFamily: 'EB Garamond,serif', fontSize: '1rem' }}>
                Three movements, as old as the desert itself.
              </p>
              <Divider />
            </InviewFade>

            <div className="relative grid grid-cols-1 md:grid-cols-3 gap-6">
              {/* Connecting line */}
              <div className="hidden md:block absolute top-[3.25rem] left-[18%] right-[18%] h-px"
                style={{ background: 'linear-gradient(to right, rgba(214,162,74,0.4), rgba(214,162,74,0.15), rgba(214,162,74,0.4))' }} />

              {PROCESS.map((step, i) => {
                const Icon = step.icon;
                return (
                  <InviewFade key={step.title} delay={i * 0.15}>
                    <motion.div
                      className="relative group flex flex-col items-center text-center p-10 bg-[#181512]/50 border border-[#D6A24A]/10 hover:border-[#D6A24A]/35 transition-all duration-300"
                      whileHover={{ y: -6 }}
                    >
                      <Corners accent="rgba(214,162,74,0.15)" />

                      <div className="relative z-10 w-[6.5rem] h-[6.5rem] rounded-full border border-[#D6A24A]/35 bg-[#0C0B0A] flex items-center justify-center mb-8 text-[#D6A24A] group-hover:border-[#D6A24A]/70 transition-colors">
                        <motion.div animate={{ opacity: [0.12, 0.28, 0.12] }} transition={{ duration: 3, repeat: Infinity, delay: i * 0.5 }}
                          className="absolute inset-0 rounded-full bg-[#D6A24A]" />
                        <Icon size={28} className="relative z-10" />
                      </div>

                      <span className="text-[9px] sm:text-[10px] uppercase tracking-[0.4em] text-[#D6A24A]/70 mb-3">{step.eyebrow}</span>
                      <h3 className="text-base sm:text-lg text-[#FFF8E7] mb-4 font-semibold" style={{ fontFamily: 'Cinzel,serif', letterSpacing: '0.04em' }}>{step.title}</h3>
                      <p className="text-[#A69B88] leading-relaxed text-sm sm:text-base" style={{ fontFamily: 'EB Garamond,serif' }}>
                        {step.body}
                      </p>
                    </motion.div>
                  </InviewFade>
                );
              })}
            </div>
          </div>
        </section>

        {/* ── TECH STACK ── */}
        <section className="py-20 px-6">
          <div className="max-w-6xl mx-auto">
            <InviewFade className="mb-14 text-center">
              <div className="flex items-center justify-center gap-3 mb-5">
                <Cpu size={14} className="text-[#D6A24A]" />
                <span className="text-[10px] tracking-[0.5em] uppercase text-[#A69B88]">Instruments of the Work</span>
                <Cpu size={14} className="text-[#D6A24A]" />
              </div>
              <Divider />
            </InviewFade>

            <div className="grid grid-cols-2 sm:grid-cols-3 gap-4">
              {STACK.map((item, i) => (
                <InviewFade key={item.label} delay={i * 0.08}>
                  <motion.div
                    className="group relative p-6 sm:p-8 bg-[#181512]/50 border border-[#D6A24A]/10 hover:border-[#D6A24A]/35 transition-all duration-300"
                    whileHover={{ y: -4 }}
                  >
                    <Corners accent="rgba(214,162,74,0.12)" />
                    <div className="text-xs sm:text-sm uppercase tracking-[0.2em] text-[#FFF8E7] mb-2 font-jost group-hover:text-[#D6A24A] transition-colors">{item.label}</div>
                    <div className="text-[10px] sm:text-xs text-[#A69B88] uppercase tracking-[0.15em]">{item.desc}</div>
                  </motion.div>
                </InviewFade>
              ))}
            </div>
          </div>
        </section>

        {/* ── CREDITS ── */}
        <section className="py-28 px-6">
          <div className="max-w-6xl mx-auto">
            <InviewFade className="text-center mb-20">
              <div className="flex items-center justify-center gap-4 mb-6">
                <div className="h-px w-12" style={{ background: 'linear-gradient(to right, transparent, rgba(214,162,74,0.5))' }} />
                <ImperialSeal size={12} />
                <span className="text-[10px] tracking-[0.5em] uppercase text-[#A69B88]">Acknowledgements</span>
                <ImperialSeal size={12} />
                <div className="h-px w-12" style={{ background: 'linear-gradient(to left, transparent, rgba(214,162,74,0.5))' }} />
              </div>
              <h2 className="text-3xl sm:text-4xl font-semibold mb-4"
                style={{ fontFamily: 'Cinzel,serif', color: '#FFF8E7', letterSpacing: '0.07em', textShadow: '0 0 20px rgba(214,162,74,0.1)' }}>
                Credits
              </h2>
              <Divider />
            </InviewFade>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              {CREDITS.map((c, i) => {
                const Icon = c.icon;
                return (
                  <InviewFade key={c.title} delay={i * 0.14}>
                    <motion.div
                      className="group relative p-10 sm:p-12 bg-[#181512]/50 border border-[#D6A24A]/10 hover:border-[#D6A24A]/35 transition-all duration-300 h-full"
                      whileHover={{ y: -6 }}
                    >
                      <Corners accent="rgba(214,162,74,0.15)" />

                      <div className="w-14 h-14 rounded-full border border-[#D6A24A]/30 bg-[#D6A24A]/5 flex items-center justify-center mb-7 text-[#D6A24A] group-hover:border-[#D6A24A]/60 transition-colors">
                        <Icon size={22} />
                      </div>

                      <h3 className="text-xs sm:text-sm uppercase tracking-[0.25em] text-[#FFF8E7] mb-4 font-jost">{c.title}</h3>
                      <p className="text-[#A69B88] leading-relaxed text-sm sm:text-base" style={{ fontFamily: 'EB Garamond,serif' }}>
                        {c.body}
                      </p>
                    </motion.div>
                  </InviewFade>
                );
              })}
            </div>
          </div>
        </section>

        {/* ── FOOTER CTA ── */}
        <section className="py-28 px-6 text-center">
          <div className="max-w-2xl mx-auto">
            <InviewFade>
              <div className="relative group inline-block mb-10">
                <motion.div
                  className="absolute inset-0 bg-[#D6A24A] rounded-full blur-3xl"
                  animate={{ opacity: [0.1, 0.22, 0.1] }} transition={{ duration: 4, repeat: Infinity }}
                />
                <ImperialSeal size={72} spin={true} />
              </div>

              <Divider label="The Spice Must Flow" />

              <p className="text-sm sm:text-base text-[#A69B88] leading-loose mb-12" style={{ fontFamily: 'EB Garamond,serif', fontStyle: 'italic', fontSize: '1rem' }}>
                The archive is open. The Machine-God awaits your question.
              </p>

              <motion.button
                onClick={() => navigate('/oracle')}
                className="px-14 py-5 text-xs sm:text-sm tracking-[0.3em] uppercase font-semibold"
                style={{ fontFamily: 'Jost,sans-serif', background: '#C68835', color: '#0C0B0A', clipPath: 'polygon(14px 0%,100% 0%,calc(100% - 14px) 100%,0% 100%)', boxShadow: '0 0 30px rgba(198,136,53,0.15)' }}
                whileHover={{ background: '#D6A24A', boxShadow: '0 0 40px rgba(214,162,74,0.3)', y: -2 }}
                whileTap={{ scale: 0.97 }}
              >
                Enter the Oracle
              </motion.button>
            </InviewFade>
          </div>
        </section>

      </div>
    </div>
  );
}