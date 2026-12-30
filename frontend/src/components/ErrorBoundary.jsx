import React from 'react';
import { AlertTriangle, RotateCcw } from 'lucide-react';

/**
 * Sleek pure-CSS animated orb background used as a graceful fallback
 * whenever WebGL is unavailable, lost, disabled, or reduced-motion is preferred.
 */
export function CSSOrbFallback({ staticMode = false }) {
  return (
    <div className="orb-fallback-bg" aria-hidden="true">
      <div
        className="orb-fallback orb-fallback--cyan"
        style={staticMode ? { animation: 'none' } : undefined}
      />
      <div
        className="orb-fallback orb-fallback--violet"
        style={staticMode ? { animation: 'none' } : undefined}
      />
      <div
        className="orb-fallback orb-fallback--emerald"
        style={staticMode ? { animation: 'none' } : undefined}
      />
      <div
        className="orb-fallback-ring"
        style={staticMode ? { animation: 'none' } : undefined}
      />
      <div className="scene-3d-vignette" />
    </div>
  );
}

/**
 * Feature-detects WebGL availability safely without throwing.
 */
export function isWebGLAvailable() {
  if (typeof window === 'undefined' || typeof document === 'undefined') {
    return false;
  }
  try {
    const canvas = document.createElement('canvas');
    const gl =
      canvas.getContext('webgl2', { powerPreference: 'low-power' }) ||
      canvas.getContext('webgl', { powerPreference: 'low-power' }) ||
      canvas.getContext('experimental-webgl');
    if (!gl) return false;
    const ext = gl.getExtension('WEBGL_lose_context');
    if (ext) ext.loseContext();
    return true;
  } catch {
    return false;
  }
}

/**
 * Specialized ErrorBoundary for Three.js / WebGL scenes.
 * Automatically degrades to CSSOrbFallback so the portfolio always stays sleek.
 */
export class WebGLErrorBoundary extends React.Component {
  constructor(props) {
    super(props);
    this.state = { hasError: false };
  }

  static getDerivedStateFromError() {
    return { hasError: true };
  }

  componentDidCatch(error) {
    if (import.meta.env.DEV) {
      // eslint-disable-next-line no-console
      console.warn('3D scene fell back to CSS backdrop:', error);
    }
  }

  render() {
    if (this.state.hasError) {
      return this.props.fallback ?? <CSSOrbFallback />;
    }
    return this.props.children;
  }
}

/**
 * App-level ErrorBoundary catching unexpected runtime errors gracefully.
 */
export default class ErrorBoundary extends React.Component {
  constructor(props) {
    super(props);
    this.state = { hasError: false, message: '' };
  }

  static getDerivedStateFromError(error) {
    return {
      hasError: true,
      message: error?.message || 'An unexpected rendering error occurred.',
    };
  }

  componentDidCatch(error) {
    if (import.meta.env.DEV) {
      // eslint-disable-next-line no-console
      console.error('Application ErrorBoundary caught:', error);
    }
  }

  handleReload = () => {
    this.setState({ hasError: false, message: '' });
    window.location.reload();
  };

  render() {
    if (this.state.hasError) {
      return (
        <div className="error-fallback section-container" role="alert">
          <AlertTriangle size={40} color="#f59e0b" />
          <h1>Something went sideways</h1>
          <p className="section-subtitle">{this.state.message}</p>
          <button type="button" className="btn-primary" onClick={this.handleReload}>
            <RotateCcw size={16} />
            Reload Interface
          </button>
        </div>
      );
    }
    return this.props.children;
  }
}
