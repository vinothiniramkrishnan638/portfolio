import React, { useMemo, useRef } from 'react';
import { useFrame, useThree } from '@react-three/fiber';
import { Float, MeshDistortMaterial, Stars } from '@react-three/drei';
import * as THREE from 'three';

function MorphingCore({ scrollRef, pointerRef, reducedMotion }) {
  const groupRef = useRef();
  const icosaRef = useRef();
  const wireRef = useRef();
  const ring1Ref = useRef();
  const ring2Ref = useRef();
  const ring3Ref = useRef();

  useFrame((state, delta) => {
    const dt = Math.min(delta, 0.05);
    const t = state.clock.getElapsedTime();
    const scroll = scrollRef.current;
    const px = pointerRef.current.x;
    const py = pointerRef.current.y;

    if (groupRef.current) {
      // Subtle travel along scroll journey while keeping hero composition clear on right side
      const targetX = THREE.MathUtils.lerp(2.1, -1.6, Math.sin(scroll * Math.PI));
      const targetY = THREE.MathUtils.lerp(0.25, -0.35, scroll) + py * 0.25;
      const targetZ = THREE.MathUtils.lerp(0, -1.5, scroll);

      groupRef.current.position.x = THREE.MathUtils.lerp(groupRef.current.position.x, targetX, dt * 2.2);
      groupRef.current.position.y = THREE.MathUtils.lerp(groupRef.current.position.y, targetY, dt * 2.2);
      groupRef.current.position.z = THREE.MathUtils.lerp(groupRef.current.position.z, targetZ, dt * 2.0);
    }

    const speed = reducedMotion ? 0.12 : 1;

    if (icosaRef.current) {
      icosaRef.current.rotation.x += dt * 0.18 * speed;
      icosaRef.current.rotation.y += dt * 0.28 * speed + scroll * 0.008;
      icosaRef.current.rotation.z = THREE.MathUtils.lerp(icosaRef.current.rotation.z, px * 0.35, dt * 2);
    }

    if (wireRef.current) {
      wireRef.current.rotation.x -= dt * 0.14 * speed;
      wireRef.current.rotation.y += dt * 0.16 * speed;
    }

    if (ring1Ref.current) {
      ring1Ref.current.rotation.x = 1.15 + Math.sin(t * 0.22 * speed) * 0.12 + scroll * 0.65;
      ring1Ref.current.rotation.z += dt * 0.24 * speed;
    }

    if (ring2Ref.current) {
      ring2Ref.current.rotation.y = 0.75 + t * 0.18 * speed + scroll * 0.85;
      ring2Ref.current.rotation.x = -0.6 + py * 0.2;
    }

    if (ring3Ref.current) {
      ring3Ref.current.rotation.z = -t * 0.12 * speed;
      ring3Ref.current.rotation.y = Math.cos(t * 0.2 * speed) * 0.25 + scroll * 0.5;
    }
  });

  return (
    <group ref={groupRef} position={[2.1, 0.25, 0]}>
      {/* Glowing morphing inner icosahedron */}
      <mesh ref={icosaRef} scale={1.38}>
        <icosahedronGeometry args={[1, 6]} />
        <MeshDistortMaterial
          color="#0e7490"
          emissive="#22d3ee"
          emissiveIntensity={0.45}
          metalness={0.78}
          roughness={0.18}
          distort={reducedMotion ? 0.08 : 0.34}
          speed={reducedMotion ? 0.4 : 1.9}
        />
      </mesh>

      {/* Outer energy wireframe shell */}
      <mesh ref={wireRef} scale={1.92}>
        <torusKnotGeometry args={[0.92, 0.24, 128, 20, 2, 3]} />
        <meshStandardMaterial
          color="#8b5cf6"
          emissive="#8b5cf6"
          emissiveIntensity={0.55}
          wireframe
          transparent
          opacity={0.28}
        />
      </mesh>

      {/* Orbital rings */}
      <mesh ref={ring1Ref}>
        <torusGeometry args={[2.55, 0.02, 16, 128]} />
        <meshStandardMaterial
          color="#22d3ee"
          emissive="#22d3ee"
          emissiveIntensity={1.2}
          transparent
          opacity={0.7}
        />
      </mesh>

      <mesh ref={ring2Ref}>
        <torusGeometry args={[3.05, 0.016, 16, 128]} />
        <meshStandardMaterial
          color="#a78bfa"
          emissive="#8b5cf6"
          emissiveIntensity={1.0}
          transparent
          opacity={0.5}
        />
      </mesh>

      <mesh ref={ring3Ref}>
        <torusGeometry args={[3.55, 0.01, 12, 120]} />
        <meshStandardMaterial
          color="#34d399"
          emissive="#10b981"
          emissiveIntensity={0.85}
          transparent
          opacity={0.34}
        />
      </mesh>
    </group>
  );
}

function TechMonoliths({ isMobile, reducedMotion }) {
  const monoliths = useMemo(() => {
    const items = [
      { pos: [-4.6, 1.5, -2.5], scale: [0.38, 1.15, 0.38], color: '#22d3ee', rot: [0.2, 0.4, 0.1], type: 'box' },
      { pos: [4.8, -2.8, -3.2], scale: [0.45, 0.45, 0.45], color: '#8b5cf6', rot: [0.5, 0.2, 0.3], type: 'octa' },
      { pos: [-3.8, -5.2, -2.8], scale: [0.36, 1.35, 0.36], color: '#6366f1', rot: [-0.2, 0.6, 0.15], type: 'box' },
      { pos: [3.9, -7.8, -3.0], scale: [0.52, 0.52, 0.52], color: '#22d3ee', rot: [0.4, 0.1, 0.5], type: 'octa' },
      { pos: [-4.4, -10.8, -2.4], scale: [0.42, 1.0, 0.42], color: '#10b981', rot: [0.15, -0.4, 0.2], type: 'box' },
      { pos: [4.2, -13.6, -3.4], scale: [0.5, 0.5, 0.5], color: '#8b5cf6', rot: [0.3, 0.5, -0.2], type: 'ico' },
    ];
    return isMobile ? items.slice(0, 4) : items;
  }, [isMobile]);

  return (
    <group>
      {monoliths.map((item, idx) => (
        <Float
          key={idx}
          speed={reducedMotion ? 0 : 1.15 + (idx % 3) * 0.25}
          rotationIntensity={reducedMotion ? 0 : 0.45}
          floatIntensity={reducedMotion ? 0 : 0.8}
        >
          <mesh position={item.pos} rotation={item.rot} scale={item.scale}>
            {item.type === 'box' && <boxGeometry args={[1, 1, 1]} />}
            {item.type === 'octa' && <octahedronGeometry args={[1, 0]} />}
            {item.type === 'ico' && <icosahedronGeometry args={[1, 0]} />}
            <meshPhysicalMaterial
              color={item.color}
              emissive={item.color}
              emissiveIntensity={0.35}
              roughness={0.2}
              metalness={0.7}
              transparent
              opacity={0.42}
              clearcoat={1}
            />
          </mesh>
        </Float>
      ))}
    </group>
  );
}

function ParticleField({ count, reducedMotion }) {
  const pointsRef = useRef();

  const positions = useMemo(() => {
    const arr = new Float32Array(count * 3);
    for (let i = 0; i < count; i += 1) {
      arr[i * 3] = (Math.random() - 0.5) * 26;
      arr[i * 3 + 1] = (Math.random() - 0.5) * 28 - 4;
      arr[i * 3 + 2] = (Math.random() - 0.5) * 18 - 4;
    }
    return arr;
  }, [count]);

  useFrame((_, delta) => {
    if (!pointsRef.current || reducedMotion) return;
    const dt = Math.min(delta, 0.05);
    pointsRef.current.rotation.y += dt * 0.018;
    pointsRef.current.rotation.x += dt * 0.006;
  });

  return (
    <points ref={pointsRef}>
      <bufferGeometry>
        <bufferAttribute
          attach="attributes-position"
          count={positions.length / 3}
          array={positions}
          itemSize={3}
        />
      </bufferGeometry>
      <pointsMaterial
        size={0.045}
        color="#a5f3fc"
        transparent
        opacity={0.65}
        sizeAttenuation
        depthWrite={false}
      />
    </points>
  );
}

function CameraRig({ scrollRef, pointerRef }) {
  const { camera } = useThree();
  const targetPos = useMemo(() => new THREE.Vector3(), []);

  useFrame((_, delta) => {
    const dt = Math.min(delta, 0.05);
    const scroll = scrollRef.current;
    const px = pointerRef.current.x;
    const py = pointerRef.current.y;

    // Smooth vertical + orbital camera journey driven by scroll progress
    targetPos.set(
      Math.sin(scroll * Math.PI * 1.4) * 1.65 + px * 0.65,
      THREE.MathUtils.lerp(0.6, -12.2, scroll) + py * 0.35,
      THREE.MathUtils.lerp(7.8, 6.2, Math.sin(scroll * Math.PI))
    );

    camera.position.lerp(targetPos, dt * 3.0);
    camera.lookAt(
      THREE.MathUtils.lerp(0.6, 0, scroll),
      THREE.MathUtils.lerp(0, -11.4, scroll),
      -1.2
    );
  });

  return null;
}

export default function Scene3D({ scrollRef, pointerRef, isMobile, reducedMotion }) {
  return (
    <>
      <color attach="background" args={['#05070d']} />
      <fog attach="fog" args={['#05070d', 10, 28]} />

      <ambientLight intensity={0.45} />
      <directionalLight position={[6, 8, 5]} intensity={1.15} color="#e0f2fe" />
      <pointLight position={[3, 2, 4]} intensity={2.2} color="#22d3ee" distance={16} />
      <pointLight position={[-5, -4, 3]} intensity={1.8} color="#8b5cf6" distance={18} />
      <pointLight position={[4, -10, 2]} intensity={1.5} color="#10b981" distance={16} />

      <Stars
        radius={42}
        depth={26}
        count={isMobile ? 600 : 1200}
        factor={2.4}
        saturation={0.25}
        fade
        speed={reducedMotion ? 0 : 0.45}
      />

      <ParticleField count={isMobile ? 160 : 340} reducedMotion={reducedMotion} />
      <MorphingCore
        scrollRef={scrollRef}
        pointerRef={pointerRef}
        reducedMotion={reducedMotion}
      />
      <TechMonoliths isMobile={isMobile} reducedMotion={reducedMotion} />
      <CameraRig scrollRef={scrollRef} pointerRef={pointerRef} />
    </>
  );
}
