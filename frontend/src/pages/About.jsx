import React from 'react';
import { Heart, Cpu, ShieldAlert, BookOpen } from 'lucide-react';
import './About.css';

const SYMPTOMS = [
  'Chest pain when breathing or coughing',
  'Persistent cough, often producing phlegm or pus',
  'Fever, sweating and shaking chills',
  'Shortness of breath and laboured breathing',
  'Fatigue and general malaise',
  'Confusion or altered mental awareness (especially in elderly)',
  'Nausea, vomiting or diarrhoea',
  'Lower than normal body temperature in immunocompromised patients',
];

export default function About() {
  return (
    <div className="container about-page">

      <div className="about-hero">
        <div className="about-eyebrow">
          <BookOpen size={11} /> Clinical Reference
        </div>
        <h1>Understanding Pneumonia & AI Diagnostics</h1>
        <p>How PNEUMONET supports faster, more accessible pulmonary screening.</p>
      </div>

      <div className="about-sections">

        {/* What is Pneumonia */}
        <div className="about-card">
          <div className="about-card-header">
            <div className="about-card-icon"><Heart size={17} color="#fff" /></div>
            <h2>What is Pneumonia?</h2>
          </div>
          <div className="about-card-body">
            <p>
              Pneumonia is an acute respiratory infection that inflames the alveoli — the microscopic
              air sacs — in one or both lungs. The alveoli may fill with fluid or purulent exudate,
              impairing gas exchange and producing the hallmark symptoms of cough, fever, and
              dyspnoea. Causative organisms include bacteria, viruses, and fungi.
            </p>
            <p>
              Pneumonia is a leading cause of morbidity and mortality worldwide. It is most
              dangerous for infants, elderly patients over 65, and individuals with comorbidities
              or a compromised immune system. Early detection and treatment are critical.
            </p>

            <div className="symptoms-list">
              {SYMPTOMS.map(s => (
                <div key={s} className="symptom-item">
                  <span className="symptom-dot" />
                  {s}
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* How the AI works */}
        <div className="about-card">
          <div className="about-card-header">
            <div className="about-card-icon"><Cpu size={17} color="#fff" /></div>
            <h2>How PNEUMONET Works</h2>
          </div>
          <div className="about-card-body">
            <p>
              <strong>PNEUMONET</strong> — Pneumonia X-Ray Network — is an AI-assisted system that
              analyses digital chest radiographs and highlights the lung regions that influenced
              its result, helping support faster and more informed screening.
            </p>
          </div>
        </div>

        {/* Disclaimer */}
        <div className="about-card disclaimer-card">
          <div className="about-card-header">
            <div className="about-card-icon"><ShieldAlert size={17} color="#fff" /></div>
            <h2>Medical Disclaimer</h2>
          </div>
          <div className="about-card-body">
            <p className="disclaimer-text">
              PNEUMONET is developed strictly for supplementary screening and educational purposes.
              It is <strong>not a replacement</strong> for a professional medical diagnosis by a
              certified radiologist or licensed physician. AI predictions may contain errors and
              must not be used as the sole basis for any clinical decision.
              If you suspect pneumonia or are experiencing severe respiratory distress, seek
              immediate emergency medical care.
            </p>
          </div>
        </div>

      </div>
    </div>
  );
}
