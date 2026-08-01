import { useState, useEffect } from 'react';
import { fetchVoiceToken } from './services/api';
import {
  LiveKitRoom,
  RoomAudioRenderer,
  VoiceAssistantControlBar,
  BarVisualizer,
  useVoiceAssistant,
} from '@livekit/components-react';
import '@livekit/components-styles';
import { Mic, MicOff, Loader2 } from 'lucide-react';
import { motion } from 'motion/react';

function VoiceVisualizer() {
  const { state, audioTrack } = useVoiceAssistant();

  return (
    <div className="flex flex-col items-center gap-12">
      <div className="w-48 h-48 rounded-full border border-[#D6A24A]/50 flex items-center justify-center relative mx-auto">
        {state === 'speaking' && (
          <div className="absolute inset-0 rounded-full border border-[#D6A24A] animate-ping opacity-20" />
        )}
        
        <img 
          src="/images/omnius.webp" 
          alt="Omnius" 
          className={`absolute inset-0 w-full h-full object-cover rounded-full transition-opacity duration-1000 ${state === 'speaking' ? 'opacity-90' : 'opacity-40'}`}
        />

        <div className={`transition-all duration-1000 z-10 ${state === 'speaking' ? 'scale-110 drop-shadow-[0_0_30px_rgba(214,162,74,1)]' : 'scale-100'}`}>
           <BarVisualizer
             state={state}
             barCount={5}
             trackRef={audioTrack}
             className="w-32 h-32 text-[#D6A24A] drop-shadow-md"
             options={{ minHeight: 20 }}
           />
        </div>
      </div>
      
      <div className="space-y-2 text-center h-16 px-4">
        <h2 className="text-lg sm:text-2xl md:text-3xl tracking-widest uppercase text-[#D6A24A]">
          {state === 'connecting' ? 'Establishing Link...' : 
           state === 'listening' ? 'Omnius is Listening' : 
           state === 'speaking' ? 'Omnius is Speaking' : 'Vocal Channel Active'}
        </h2>
      </div>

      <VoiceAssistantControlBar 
         controls={{ leave: true, mic: true }} 
         className="bg-[#0C0B0A]/80 backdrop-blur-md border border-[#D6A24A]/30 p-3 rounded-full shadow-[0_10px_40px_rgba(0,0,0,0.8)]"
      />
    </div>
  );
}

export default function VoiceOracle() {
  const [token, setToken] = useState<string | null>(null);
  const [url, setUrl] = useState<string | null>(null);
  const [connecting, setConnecting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const connect = async () => {
    setConnecting(true);
    setError(null);
    try {
      const data = await fetchVoiceToken();
      setToken(data.token);
      setUrl(data.url);
    } catch (e: any) {
      setError(e.message || 'Failed to connect');
    } finally {
      setConnecting(false);
    }
  };

  if (token && url) {
    return (
      <LiveKitRoom
        serverUrl={url}
        token={token}
        connect={true}
        audio={true}
        video={false}
        onDisconnected={() => {
          setToken(null);
          setUrl(null);
        }}
        className="w-full h-full flex flex-col items-center justify-center"
      >
        <RoomAudioRenderer />
        <VoiceVisualizer />
      </LiveKitRoom>
    );
  }

  return (
    <div className="text-center space-y-8 mt-12 sm:mt-24 px-4 w-full">
      <div className="w-32 h-32 sm:w-48 sm:h-48 rounded-full border border-[#D6A24A]/50 flex items-center justify-center relative mx-auto group">
        <div className="absolute inset-0 rounded-full border border-[#D6A24A] animate-ping opacity-20" />
        <Mic className="w-10 h-10 sm:w-16 sm:h-16 text-[#D6A24A] group-hover:scale-110 transition-transform" />
      </div>
      <div className="space-y-2">
        <h2 className="text-xl sm:text-3xl tracking-widest uppercase text-[#D6A24A]">Vocal Channel Offline</h2>
        <p className="text-[#A69B88] text-sm sm:text-base">Initiate connection to speak directly with Omnius.</p>
        {error && <p className="text-red-500/80 text-sm mt-2">{error}</p>}
      </div>
      <button 
        onClick={connect}
        disabled={connecting}
        className="px-6 py-4 sm:px-8 sm:py-4 bg-[#C68835] hover:bg-[#D6A24A] transition-all uppercase tracking-widest sm:tracking-[0.3em] text-[#090909] disabled:opacity-50 font-semibold shadow-[0_0_20px_rgba(198,136,53,0.15)] rounded-sm"
      >
        {connecting ? <Loader2 className="w-5 h-5 sm:w-6 sm:h-6 animate-spin mx-auto" /> : 'Establish Voice Link'}
      </button>
    </div>
  );
}
