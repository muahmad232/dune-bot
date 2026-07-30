import { motion } from 'motion/react';

export default function ImperialSeal({ size = 36, spin = false }: { size?: number; spin?: boolean }) {
  return (
    <motion.svg width={size} height={size} viewBox="0 0 60 60" fill="none"
      animate={spin ? { rotate: 360 } : {}}
      transition={spin ? { duration: 28, repeat: Infinity, ease: "linear" } : {}}>
      <circle cx="30" cy="30" r="27" stroke="rgba(214,162,74,0.45)" strokeWidth="0.7" />
      <circle cx="30" cy="30" r="21" stroke="rgba(214,162,74,0.28)" strokeWidth="0.5" />
      <circle cx="30" cy="30" r="13" stroke="rgba(214,162,74,0.18)" strokeWidth="0.5" />
      <circle cx="30" cy="30" r="4.5" fill="rgba(214,162,74,0.55)" />
      {[0,30,60,90,120,150,180,210,240,270,300,330].map(a => (
        <line key={a} x1="30" y1="30"
          x2={30+21*Math.cos(a*Math.PI/180)} y2={30+21*Math.sin(a*Math.PI/180)}
          stroke="rgba(214,162,74,0.18)" strokeWidth="0.5"/>
      ))}
      {[0,45,90,135,180,225,270,315].map(a => (
        <circle key={a} cx={30+27*Math.cos(a*Math.PI/180)} cy={30+27*Math.sin(a*Math.PI/180)} r="1.4" fill="rgba(214,162,74,0.5)"/>
      ))}
    </motion.svg>
  );
}
