import { useState } from 'react';
import { motion, AnimatePresence } from 'motion/react';
import { MessageSquare, Mic, Globe, X } from 'lucide-react';
import { Link } from 'react-router';
import ChatInterface from './ChatInterface';
import VoiceOracle from './VoiceOracle';
import ImperialSeal from './ImperialSeal';

export default function Oracle() {
  const [mode, setMode] = useState<'text' | 'voice'>('text');

  return (
    <div className="min-h-screen bg-[#0C0B0A] text-[#FFF8E7] overflow-hidden font-jost selection:bg-[#D6A24A] selection:text-[#120a00]">
      {/* Dynamic Background Image */}
      <div 
        className="fixed inset-0 z-0 bg-cover bg-center bg-no-repeat opacity-60" 
        style={{ backgroundImage: 'url(/images/planets/arrakis.webp)' }}
      />
      
      <div className="fixed inset-0 z-0 bg-[#0C0B0A]/50" />
      
      {/* Ambient Vignette & Grain */}
      <div className="fixed inset-0 z-0 pointer-events-none opacity-50 mix-blend-multiply"
        style={{ background: 'radial-gradient(circle, transparent 20%, #000 120%)' }} />
      <div className="fixed inset-0 z-0 pointer-events-none opacity-5"
        style={{ backgroundImage: 'url("data:image/svg+xml,%3Csvg viewBox=%220 0 200 200%22 xmlns=%22http://www.w3.org/2000/svg%22%3E%3Cfilter id=%22noiseFilter%22%3E%3CfeTurbulence type=%22fractalNoise%22 baseFrequency=%220.65%22 numOctaves=%223%22 stitchTiles=%22stitch%22/%3E%3C/filter%3E%3Crect width=%22100%25%22 height=%22100%25%22 filter=%22url(%23noiseFilter)%22/%3E%3C/svg%3E")' }} />
      
      {/* Subtle Scan Lines */}
      <div className="fixed inset-0 z-0 pointer-events-none opacity-[0.03] mix-blend-overlay"
        style={{ backgroundImage: 'repeating-linear-gradient(to bottom, transparent, transparent 2px, #fff 2px, #fff 4px)', backgroundSize: '100% 4px' }} />

      {/* Floating dust & radial amber glow */}
      <div className="fixed inset-0 z-0 pointer-events-none opacity-[0.06] mix-blend-screen"
        style={{ backgroundImage: 'radial-gradient(circle at 50% 50%, rgba(214,162,74,0.4) 0%, transparent 70%)' }} />


      {/* Navigation */}
      <nav className="fixed top-0 w-full z-50 p-4 sm:p-6 flex justify-between items-center bg-[#0C0B0A]/80 backdrop-blur-md border-b border-[#D6A24A]/30 shadow-[0_4px_30px_rgba(0,0,0,0.5)]">
        <div className="flex items-center gap-4 sm:gap-8">
          <Link to="/" className="flex items-center gap-3 group px-2 py-1 rounded-sm transition-all hover:bg-[#D6A24A]/10">
            <div className="group-hover:scale-110 transition-transform duration-500">
              <ImperialSeal size={28} spin={true} />
            </div>
            <span className="text-lg sm:text-xl font-medium tracking-[0.2em] uppercase text-[#D6A24A] group-hover:text-[#F2C76B] transition-colors hidden sm:block">Leave Omnius</span>
          </Link>
        </div>
        <div className="flex gap-4">
          <button 
            onClick={() => setMode('text')}
            className={`flex items-center gap-2 px-3 sm:px-4 py-2 rounded-none border transition-all ${
              mode === 'text' ? 'border-[#D6A24A] bg-[#D6A24A]/10 text-[#D6A24A]' : 'border-[#D6A24A]/30 hover:border-[#D6A24A]/60'
            }`}
          >
            <MessageSquare className="w-4 h-4" />
            <span className="uppercase tracking-widest text-[10px] sm:text-xs">Text Comm</span>
          </button>
          <button 
            onClick={() => setMode('voice')}
            className={`flex items-center gap-2 px-3 sm:px-4 py-2 rounded-none border transition-all ${
              mode === 'voice' ? 'border-[#D6A24A] bg-[#D6A24A]/10 text-[#D6A24A]' : 'border-[#D6A24A]/30 hover:border-[#D6A24A]/60'
            }`}
          >
            <Mic className="w-4 h-4" />
            <span className="uppercase tracking-widest text-[10px] sm:text-xs">Voice Comm</span>
          </button>
        </div>
      </nav>

      {/* Main Content Area */}
      <div className="relative z-10 pt-24 sm:pt-32 pb-10 px-4 sm:px-6 w-full max-w-7xl mx-auto flex flex-col justify-center min-h-screen">
        <AnimatePresence mode="wait">
          {mode === 'text' ? (
            <motion.div 
              key="text"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -20 }}
              className="flex-1 flex flex-col w-full h-[calc(100vh-8rem)]"
            >
              <ChatInterface />
            </motion.div>
          ) : (
            <motion.div 
              key="voice"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -20 }}
              className="flex-1 flex flex-col items-center justify-center w-full"
            >
              <VoiceOracle />
            </motion.div>
          )}
        </AnimatePresence>
      </div>
    </div>
  );
}
