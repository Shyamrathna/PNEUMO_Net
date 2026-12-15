import React, { useState, useRef } from 'react';
import {
  UploadCloud, FileImage, FileWarning, ArrowRight, Loader,
  X, AlertTriangle, CheckCircle, Info, Stethoscope, Maximize2,
  FileText, User, Calendar, Droplets, Activity, ShieldCheck,
  ScanLine, Cpu, ClipboardList
} from 'lucide-react';
import './Home.css';

const BLOOD_GROUPS = ['A+','A-','B+','B-','AB+','AB-','O+','O-'];

export default function Home() {
  const [file,       setFile]       = useState(null);
  const [preview,    setPreview]    = useState(null);
  const [loading,    setLoading]    = useState(false);
  const [result,     setResult]     = useState(null);
  const [error,      setError]      = useState(null);
  const [lightbox,   setLightbox]   = useState(null);
  const [pdfLoading, setPdfLoading] = useState(false);

  const [name,  setName]  = useState('');
  const [age,   setAge]   = useState('');
  const [sex,   setSex]   = useState('');
  const [blood, setBlood] = useState('');

  const fileRef = useRef();

  const pickFile = f => {
    if (!f) return;
    if (!f.type.startsWith('image/')) { setError('Please select a JPEG or PNG image.'); return; }
    setFile(f); setPreview(URL.createObjectURL(f));
    setResult(null); setError(null);
  };

  const clear = () => {
    setFile(null); setPreview(null); setResult(null); setError(null);
    if (fileRef.current) fileRef.current.value = '';
  };

  const analyze = async () => {
    if (!file) return;
    setLoading(true); setError(null);
    const fd = new FormData();
    fd.append('file', file);
    fd.append('patient_name', name);
    fd.append('patient_age', age);
    fd.append('patient_sex', sex);
    fd.append('patient_blood_group', blood);
    try {
      const r = await fetch('http://localhost:8000/api/predict', { method:'POST', body:fd });
      if (!r.ok) throw new Error(r.statusText);
      const d = await r.json();
      if (d.error) throw new Error(d.error);
      setResult(d);
    } catch(e) {
      setError('Analysis failed. Ensure the backend is running on port 8000.');
    } finally { setLoading(false); }
  };

  const downloadPDF = async () => {
    if (!result || !file) return;
    setPdfLoading(true);
    try {
      const fd = new FormData();
      fd.append('file', file);
      fd.append('patient_name', name);
      fd.append('patient_age', age);
      fd.append('patient_sex', sex);
      fd.append('patient_blood_group', blood);
      fd.append('prediction', result.prediction);
      fd.append('confidence', result.confidence);
      fd.append('severity', result.severity);
      fd.append('condition_explanation', result.condition_explanation);
      fd.append('treatment_recommendations', result.treatment_recommendations);
      fd.append('original_image', result.original_image);
      fd.append('gradcam_image', result.gradcam_image);
      const r = await fetch('http://localhost:8000/api/generate-report', { method:'POST', body:fd });
      if (!r.ok) throw new Error('PDF failed');
      const blob = await r.blob();
      const a = document.createElement('a');
      a.href = URL.createObjectURL(blob);
      a.download = `PNEUMONET_${(name||'Patient').replace(/\s+/g,'_')}.pdf`;
      a.click();
      URL.revokeObjectURL(a.href);
    } catch(e) {
      setError('PDF generation failed. Please try again.');
    } finally { setPdfLoading(false); }
  };

  const isPneumonia = result?.prediction === 'PNEUMONIA';

  return (
    <div className="home-page">

      {/* ── Hero Band ────────────────────────────────────── */}
      <section className="hero-band">
        <div className="hero-inner">
          <div className="hero-eyebrow">
            <Activity size={11} /> AI-Powered Pulmonary Screening
          </div>
          <h1 className="hero-title">
            Detect <em>Pneumonia</em><br/>from Chest X-Rays Instantly
          </h1>
          <p className="hero-sub">
            Upload a chest radiograph and receive an AI-assisted diagnosis
            with highlighted regions of interest — in seconds.
          </p>
          <div className="hero-chips">
            <div className="hero-chip">
              <div className="hero-chip-icon"><Cpu size={10} color="#fff" /></div>
              AI-Assisted Analysis
            </div>
            <div className="hero-chip">
              <div className="hero-chip-icon"><ScanLine size={10} color="#fff" /></div>
              Visual Highlighting
            </div>
            <div className="hero-chip">
              <div className="hero-chip-icon"><ShieldCheck size={10} color="#fff" /></div>
              Results in Seconds
            </div>
            <div className="hero-chip">
              <div className="hero-chip-icon"><FileText size={10} color="#fff" /></div>
              PDF Report Export
            </div>
          </div>
        </div>
      </section>

      {/* ── Workspace ────────────────────────────────────── */}
      <div className={`workspace ${result ? 'workspace-split' : ''}`}>

        {/* ── LEFT: Input Panel ─────────────────────────── */}
        <div className="input-panel">

          {/* Step 1 — Patient Info */}
          <div className="panel-section">
            <div className="section-bar">
              <span className="section-bar-num">1</span>
              <span className="section-bar-title">Patient Information</span>
            </div>
            <div className="section-body">
              <div className="form-grid">

                <div className="form-field form-full">
                  <label className="form-label" htmlFor="pname">
                    <User size={11} /> Full Name
                  </label>
                  <input id="pname" className="form-input" type="text"
                    placeholder="e.g. Rajesh Kumar"
                    value={name} onChange={e => setName(e.target.value)} />
                </div>

                <div className="form-field">
                  <label className="form-label" htmlFor="page">
                    <Calendar size={11} /> Age
                  </label>
                  <input id="page" className="form-input" type="number"
                    placeholder="e.g. 45" min="0" max="120"
                    value={age} onChange={e => setAge(e.target.value)} />
                </div>

                <div className="form-field">
                  <label className="form-label">
                    <User size={11} /> Sex
                  </label>
                  <div className="sex-toggle">
                    {['Male','Female','Other'].map(s => (
                      <button key={s} type="button"
                        className={`sex-btn${sex===s?' sex-btn-active':''}`}
                        onClick={() => setSex(s)}>{s}</button>
                    ))}
                  </div>
                </div>

                <div className="form-field">
                  <label className="form-label" htmlFor="pblood">
                    <Droplets size={11} /> Blood Group
                  </label>
                  <select id="pblood" className="form-input form-select"
                    value={blood} onChange={e => setBlood(e.target.value)}>
                    <option value="">Select…</option>
                    {BLOOD_GROUPS.map(b => <option key={b} value={b}>{b}</option>)}
                  </select>
                </div>

              </div>
            </div>
          </div>

          {/* Step 2 — Upload */}
          <div className="panel-section">
            <div className="section-bar">
              <span className="section-bar-num">2</span>
              <span className="section-bar-title">Upload Chest X-Ray</span>
            </div>
            <div className="section-body">
              <div
                className={`dropzone${file ? ' has-file' : ''}`}
                onDragOver={e => e.preventDefault()}
                onDrop={e => { e.preventDefault(); pickFile(e.dataTransfer.files[0]); }}
                onClick={() => !file && fileRef.current.click()}
              >
                <input type="file" ref={fileRef} accept="image/*" style={{display:'none'}}
                  onChange={e => pickFile(e.target.files[0])} />

                {!file ? (
                  <div className="dz-inner">
                    <div className="dz-icon">
                      <UploadCloud size={26} color="var(--purple-700)" />
                    </div>
                    <p className="dz-title">Drop your X-ray here</p>
                    <p className="dz-hint">or click to browse files</p>
                    <div className="dz-types">
                      <span className="dz-type-chip">JPEG</span>
                      <span className="dz-type-chip">PNG</span>
                      <span className="dz-type-chip">DICOM</span>
                    </div>
                  </div>
                ) : (
                  <div className="preview-wrap">
                    <img src={preview} alt="X-Ray preview" className="img-preview" />
                    <div className="file-chip">
                      <FileImage size={13} color="var(--purple-700)" />
                      <span>{file.name}</span>
                    </div>
                  </div>
                )}
              </div>
            </div>
          </div>

          {/* Error */}
          {error && (
            <div className="error-strip">
              <FileWarning size={16} style={{flexShrink:0, marginTop:1}} />
              {error}
            </div>
          )}

          {/* Action bar */}
          <div className="action-bar">
            {file && (
              <button className="btn btn-ghost" onClick={clear} disabled={loading}>
                Clear
              </button>
            )}
            <button className="btn btn-primary btn-analyze"
              disabled={!file || loading} onClick={analyze}>
              {loading
                ? <><Loader className="spin" size={16}/> Analysing…</>
                : <>Run Diagnosis <ArrowRight size={16}/></>}
            </button>
          </div>

        </div>{/* /input-panel */}

        {/* ── RIGHT: Results Panel ──────────────────────── */}
        {result && (
          <div className="results-panel">

            {/* Verdict banner */}
            <div className={`verdict-banner ${isPneumonia ? 'verdict-pneumonia' : 'verdict-normal'}`}>
              <div className="verdict-left">
                <div className="verdict-icon">
                  {isPneumonia
                    ? <AlertTriangle size={26} color="#fff" />
                    : <CheckCircle  size={26} color="#fff" />}
                </div>
                <div className="verdict-text">
                  <p className="verdict-label">AI Diagnostic Result</p>
                  <p className="verdict-title">
                    {isPneumonia ? 'Pneumonia Detected' : 'No Pneumonia Found'}
                  </p>
                </div>
              </div>
              <div className="verdict-conf">
                <p className="verdict-conf-pct">
                  {(result.confidence * 100).toFixed(1)}%
                </p>
                <p className="verdict-conf-label">Confidence</p>
              </div>
            </div>

            {/* Thin confidence bar */}
            <div className="conf-track-wrap"
              style={{ background: isPneumonia ? 'rgba(127,29,29,0.4)' : 'rgba(20,83,45,0.4)' }}>
              <div className="conf-track">
                <div className="conf-fill" style={{ width:`${result.confidence*100}%` }} />
              </div>
            </div>

            {/* Body */}
            <div className="results-body">

              {/* Patient meta */}
              {(name||age||sex||blood) && (
                <div className="patient-meta">
                  {name  && <div className="meta-chip"><User size={11}/>{name}</div>}
                  {age   && <div className="meta-chip"><Calendar size={11}/>{age} yrs</div>}
                  {sex   && <div className="meta-chip"><User size={11}/>{sex}</div>}
                  {blood && <div className="meta-chip"><Droplets size={11}/>{blood}</div>}
                </div>
              )}

              {/* Scan images */}
              <div className="scan-grid">
                {[
                  { src: result.original_image, title:'Original X-Ray',      fig:'Fig. 01', caption:'Raw radiograph' },
                  { src: result.gradcam_image,  title:'Highlighted Regions', fig:'Fig. 02', caption:'Areas of interest — warm colours = focus areas' },
                ].map(({ src, title, fig, caption }) => (
                  <div key={fig} className="scan-card" onClick={() => setLightbox(src)}>
                    <div className="scan-card-head">
                      <span className="scan-card-title">{title}</span>
                      <span className="scan-fig-label">{fig}</span>
                    </div>
                    <div className="scan-frame">
                      <img src={src} alt={title} />
                      <div className="scan-hover-hint">
                        <Maximize2 size={28} color="#fff" />
                      </div>
                    </div>
                    <p className="scan-caption">{caption}</p>
                  </div>
                ))}
              </div>

              {/* Assessment */}
              <div className="assessment-stack">

                <div className={`assess-card card-severity ${isPneumonia ? 'is-pneumonia' : 'is-normal'}`}>
                  <div className="assess-head">
                    {isPneumonia
                      ? <AlertTriangle size={14} />
                      : <CheckCircle  size={14} />}
                    <h4>Severity / Status</h4>
                  </div>
                  <div className="assess-body">
                    <p>{result.severity}</p>
                  </div>
                </div>

                <div className="assess-card card-info">
                  <div className="assess-head">
                    <Info size={14} />
                    <h4>Condition Explanation</h4>
                  </div>
                  <div className="assess-body">
                    <p>{result.condition_explanation}</p>
                  </div>
                </div>

                <div className="assess-card card-recs">
                  <div className="assess-head">
                    <ClipboardList size={14} />
                    <h4>Clinical Recommendations</h4>
                  </div>
                  <div className="assess-body">
                    <div className="treatment-lines"
                      dangerouslySetInnerHTML={{
                        __html: result.treatment_recommendations.replace(/\n/g, '<br/>')
                      }} />
                  </div>
                </div>

              </div>{/* /assessment-stack */}

              {/* PDF download */}
              <div className="pdf-row">
                <button className="btn-pdf" onClick={downloadPDF} disabled={pdfLoading}>
                  {pdfLoading
                    ? <><Loader className="spin" size={15}/> Generating…</>
                    : <><FileText size={15}/> Download PDF Report</>}
                </button>
              </div>

            </div>{/* /results-body */}
          </div>
        )}{/* /results-panel */}

      </div>{/* /workspace */}

      {/* ── Lightbox ──────────────────────────────────── */}
      {lightbox && (
        <div className="lightbox" onClick={() => setLightbox(null)}>
          <div className="lightbox-inner" onClick={e => e.stopPropagation()}>
            <button className="lightbox-close" onClick={() => setLightbox(null)}>
              <X size={20} />
            </button>
            <img src={lightbox} alt="Full-size scan" className="lightbox-img" />
          </div>
        </div>
      )}

    </div>
  );
}
