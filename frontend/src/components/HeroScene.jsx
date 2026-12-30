import React, { useEffect, useRef, useState } from 'react';
import { Canvas } from '@react-three/fiber';
import Scene3D from './Scene3D.jsx';
import { CSSOrbFallback, WebGLErrorBoundary, isWebGLAvailable } from './ErrorBoundary.jsx';

export default function HeroScene() {
  const scrollRef = useRef(0);
  const pointerRef = useRef({ x: 0, y: 0 });
  const [canRender3D, setCanRender3D] = useState(true);
  const [contextLost, setContextLost] = useState(false);
  const [isMobile, setIsMobile] = useState(false);
  const [reducedMotion, setReducedMotion] = useState(false);

  useEffect(() => {
    setCanRender3D(isWebGLAvailable());

    const mobileQuery = window.matchMedia('(max-width: 768px)');
    const motionQuery = window.matchMedia('(prefers-reduced-motion: reduce)');

    const updateMedia = () => {
      setIsMobile(mobileQuery.matches);
      setReducedMotion(motionQuery.matches);
    };
    updateMedia();

    mobileQuery.addEventListener?.('change', updateMedia);
    motionQuery.addEventListener?.('change', updateMedia);

    const handleScroll = () => {
      const doc = document.documentElement;
      const maxScroll = Math.max(doc.scrollHeight - window.innerHeight, 1);
      scrollRef.current = Math.min(Math.max(window.scrollY / maxScroll, 0), 1);
    };

    const handlePointerMove = (e) => {
      if (motionQuery.matches) return;
      pointerRef.current.x = (e.clientX / window.innerWidth) * 2 - 1;
      pointerRef.current.y = -((e.clientY / window.innerHeight) * 2 - 1);
    };

    handleScroll();
    window.addEventListener('scroll', handleScroll, { passive: true });
    window.addEventListener('pointermove', handlePointerMove, { passive: true });

    return () => {
      mobileQuery.removeEventListener?.('change', updateMedia);
      motionQuery.removeEventListener?.('change', updateMedia);
      window.removeEventListener('scroll', handleScroll);
      window.removeEventListener('pointermove', handlePointerMove);
    };
  }, []);

  if (!canRender3D || contextLost) {
    return <CSSOrbFallback staticMode={reducedMotion} />;
  }

  return (
    <div className="scene-3d-backdrop" aria-hidden="true">
      <WebGLErrorBoundary fallback={<CSSOrbFallback staticMode={reducedMotion} />}>
        <div className="scene-3d-canvas-wrap">
          <Canvas
            dpr={[1, 1.5]}
            camera={{ position: [0, 0.6, 7.8], fov: 44, near: 0.1, far: 100 }}
            gl={{
              antialias: !isMobile,
              powerPreference: 'high-performance',
              alpha: false,
            }}
            onCreated={({ gl }) => {
              const canvas = gl.domElement;
              const onLost = (event) => {
                event.preventDefault();
                setContextLost(true);
              };
              const onRestored = () => {
                setContextLost(false);
              };
              canvas.addEventListener('webglcontextlost', onLost, false);
              canvas.addEventListener('webglcontextrestored', onRestored, false);
            }}
          >
            <Scene3D
              scrollRef={scrollRef}
              pointerRef={pointerRef}
              isMobile={isMobile}
              reducedMotion={reducedMotion}
            />
          </Canvas>
        </div>
      </WebGLErrorBoundary>
      <div className="scene-3d-vignette" />
    </div>
  );
}
