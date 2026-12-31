import React from 'react';
import { Link } from 'react-router-dom';
import { Github, Hexagon, Linkedin, Mail, Twitter } from 'lucide-react';

export default function Footer({ profile }) {
  const year = new Date().getFullYear();
  const fullName = profile?.full_name || 'Vinothini R';

  return (
    <footer className="footer">
      <div className="footer__inner">
        <div className="footer__brand">
          <Link to="/" className="navbar__brand">
            <span className="navbar__logo" aria-hidden="true">
              <Hexagon size={18} strokeWidth={2.2} />
            </span>
            <span>{fullName}</span>
          </Link>
          <p>
            {profile?.subheadline || 'React JS · Python FastAPI · MySQL'}
            <br />
            <a
              href="https://vinothini-3d-portfolio.vercel.app"
              target="_blank"
              rel="noopener noreferrer"
              style={{ color: 'var(--accent-cyan)', fontFamily: 'var(--font-mono)', fontSize: '0.82rem' }}
            >
              vinothini-3d-portfolio.vercel.app
            </a>
          </p>
          <div className="footer__socials">
            {profile?.github_url ? (
              <a
                href={profile.github_url}
                target="_blank"
                rel="noopener noreferrer"
                className="footer__social-btn"
                aria-label="GitHub"
              >
                <Github size={17} />
              </a>
            ) : null}
            {profile?.linkedin_url ? (
              <a
                href={profile.linkedin_url}
                target="_blank"
                rel="noopener noreferrer"
                className="footer__social-btn"
                aria-label="LinkedIn"
              >
                <Linkedin size={17} />
              </a>
            ) : null}
            {profile?.twitter_url ? (
              <a
                href={profile.twitter_url}
                target="_blank"
                rel="noopener noreferrer"
                className="footer__social-btn"
                aria-label="Twitter / X"
              >
                <Twitter size={17} />
              </a>
            ) : null}
            {profile?.email ? (
              <a
                href={`mailto:${profile.email}`}
                className="footer__social-btn"
                aria-label="Email"
              >
                <Mail size={17} />
              </a>
            ) : null}
          </div>
        </div>

        <div>
          <h4 className="footer__heading">Navigation</h4>
          <ul className="footer__links">
            <li>
              <Link to="/#about">About</Link>
            </li>
            <li>
              <Link to="/#projects">Featured Projects</Link>
            </li>
            <li>
              <Link to="/#skills">Skills Matrix</Link>
            </li>
            <li>
              <Link to="/#experience">Experience</Link>
            </li>
            <li>
              <Link to="/#education">Education &amp; Certs</Link>
            </li>
            <li>
              <Link to="/#contact">Contact</Link>
            </li>
          </ul>
        </div>

        <div>
          <h4 className="footer__heading">Interactive Modules</h4>
          <ul className="footer__links">
            <li>
              <Link to="/ai-lab">AI Tools Lab</Link>
            </li>
            <li>
              <Link to="/ai-lab?tool=code-explain">Code Explainer</Link>
            </li>
            <li>
              <Link to="/ai-lab?tool=resume-match">Resume / JD Matcher</Link>
            </li>
            <li>
              <Link to="/ai-lab?tool=prompt-enhance">Prompt Enhancer</Link>
            </li>
            <li>
              <Link to="/admin">Admin CMS Studio</Link>
            </li>
          </ul>
        </div>
      </div>

      <div className="footer__bottom">
        <span>© {year} {fullName} · vinothini-3d-portfolio.vercel.app</span>
        <span>Built with React · Three.js · FastAPI · MySQL</span>
      </div>
    </footer>
  );
}
