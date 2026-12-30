import React, { useEffect } from 'react';
import { CheckCircle2, ExternalLink, Github, Star, X } from 'lucide-react';

export default function ProjectModal({ project, onClose }) {
  useEffect(() => {
    if (!project) return undefined;

    const handleKeyDown = (event) => {
      if (event.key === 'Escape') {
        onClose();
      }
    };

    const prevOverflow = document.body.style.overflow;
    document.body.style.overflow = 'hidden';
    window.addEventListener('keydown', handleKeyDown);

    return () => {
      document.body.style.overflow = prevOverflow;
      window.removeEventListener('keydown', handleKeyDown);
    };
  }, [project, onClose]);

  if (!project) return null;

  const accent = project.accent_color || '#22d3ee';
  const techStack = Array.isArray(project.tech_stack) ? project.tech_stack : [];
  const highlights = Array.isArray(project.highlights) ? project.highlights : [];

  return (
    <div
      className="modal-overlay"
      role="dialog"
      aria-modal="true"
      aria-labelledby="project-modal-title"
      onClick={onClose}
    >
      <div className="modal-content" onClick={(e) => e.stopPropagation()}>
        <div
          className="modal-accent-bar"
          style={{
            background: `linear-gradient(90deg, ${accent}, #8b5cf6)`,
          }}
        />
        <div className="modal-body">
          <div className="modal-header">
            <div>
              <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.45rem', marginBottom: '0.7rem' }}>
                <span className="badge">{project.category || 'Engineering'}</span>
                {project.featured ? (
                  <span className="badge badge-violet">
                    <Star size={11} />
                    Featured
                  </span>
                ) : null}
              </div>
              <h2 id="project-modal-title" style={{ fontSize: 'clamp(1.45rem, 3vw, 2rem)' }}>
                {project.title}
              </h2>
            </div>

            <button
              type="button"
              className="modal-close"
              onClick={onClose}
              aria-label="Close project details"
            >
              <X size={18} />
            </button>
          </div>

          <p className="modal-description">{project.description || project.summary}</p>

          {highlights.length > 0 ? (
            <>
              <h3 className="modal-section-title">Key Engineering Highlights</h3>
              <ul className="modal-highlights">
                {highlights.map((item, idx) => (
                  <li key={idx}>
                    <CheckCircle2 size={16} />
                    <span>{item}</span>
                  </li>
                ))}
              </ul>
            </>
          ) : null}

          {techStack.length > 0 ? (
            <>
              <h3 className="modal-section-title">Architecture &amp; Stack</h3>
              <div className="modal-chips">
                {techStack.map((tech, idx) => (
                  <span key={idx} className="project-card__tech">
                    {tech}
                  </span>
                ))}
              </div>
            </>
          ) : null}

          <div className="modal-actions">
            {project.live_url ? (
              <a
                href={project.live_url}
                target="_blank"
                rel="noopener noreferrer"
                className="btn-primary"
              >
                <ExternalLink size={16} />
                Live Preview
              </a>
            ) : null}
            {project.github_url ? (
              <a
                href={project.github_url}
                target="_blank"
                rel="noopener noreferrer"
                className="btn-secondary"
              >
                <Github size={16} />
                Source Code
              </a>
            ) : null}
            <button
              type="button"
              className="btn-secondary"
              onClick={onClose}
              style={{ marginLeft: 'auto' }}
            >
              Close
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
