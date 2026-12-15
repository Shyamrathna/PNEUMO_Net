import React from 'react';
import { NavLink } from 'react-router-dom';
import { Activity, Shield } from 'lucide-react';

const Layout = ({ children }) => (
  <div className="app-shell">

    {/* ── Navbar ─────────────────────────────────────────── */}
    <header className="navbar">
      <div className="nav-inner">

        {/* Brand */}
        <NavLink to="/" className="nav-brand">
          <div className="nav-brand-mark">
            <Activity size={18} color="#fff" strokeWidth={2.5} />
          </div>
          <div className="nav-brand-text">
            <span className="nav-brand-name">PNEUMONET</span>
            <span className="nav-brand-sub">AI Diagnostic Platform</span>
          </div>
        </NavLink>

        {/* Centre pill nav */}
        <nav className="nav-links">
          <NavLink to="/"      className={({isActive}) => isActive ? 'nav-link active' : 'nav-link'}>Diagnosis</NavLink>
          <NavLink to="/about" className={({isActive}) => isActive ? 'nav-link active' : 'nav-link'}>About</NavLink>
        </nav>

        {/* Right */}
        <div className="nav-right">
          <div className="nav-pill">
            <span className="nav-pulse" />
            System Online
          </div>
        </div>

      </div>
    </header>

    <main>{children}</main>

    {/* ── Footer ─────────────────────────────────────────── */}
    <footer className="site-footer">
      <div className="footer-grid">

        <div className="footer-brand-col">
          <div className="footer-logo">
            <div className="footer-mark">
              <Activity size={16} color="#fff" strokeWidth={2.5} />
            </div>
            <span className="footer-name">PNEUMONET</span>
          </div>
          <p className="footer-desc">
            Pneumonia X-Ray Network — an AI-assisted diagnostic platform
            for rapid chest X-ray screening.
          </p>
          <p className="footer-disclaimer">
            ⚠ For supplementary screening only. Not a substitute for professional
            medical diagnosis. Always consult a qualified physician.
          </p>
        </div>

        <div>
          <p className="footer-col-title">Platform</p>
          <div className="footer-links">
            <NavLink to="/">Diagnosis</NavLink>
            <NavLink to="/about">About Pneumonia</NavLink>
            <a href="#">API Reference</a>
            <a href="#">Documentation</a>
          </div>
        </div>

        <div>
          <p className="footer-col-title">Legal & Support</p>
          <div className="footer-links">
            <a href="#">Privacy Policy</a>
            <a href="#">Terms of Use</a>
            <a href="#">Contact</a>
            <a href="#">Disclaimer</a>
          </div>
        </div>

      </div>
      <div className="footer-bottom">
        <span>© {new Date().getFullYear()} PNEUMONET AI System. All rights reserved.</span>
        <span>AI-Assisted Pulmonary Screening</span>
      </div>
    </footer>

  </div>
);

export default Layout;
