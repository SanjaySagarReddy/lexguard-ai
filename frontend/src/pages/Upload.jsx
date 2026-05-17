import { useState, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import API_URL from '../api';

function Upload() {
  const [file, setFile] = useState(null);
  const [contractType, setContractType] = useState('employment');
  const [isDragging, setIsDragging] = useState(false);
  const [error, setError] = useState('');
  const fileInputRef = useRef(null);
  const navigate = useNavigate();

  const handleDragOver = (e) => {
    e.preventDefault();
    setIsDragging(true);
  };

  const handleDragLeave = (e) => {
    e.preventDefault();
    setIsDragging(false);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setIsDragging(false);
    const droppedFile = e.dataTransfer.files[0];
    validateAndSetFile(droppedFile);
  };

  const handleFileChange = (e) => {
    const selectedFile = e.target.files[0];
    validateAndSetFile(selectedFile);
  };

  const validateAndSetFile = (file) => {
    setError('');
    if (!file) return;

    const validTypes = ['application/pdf', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document', 'text/plain'];
    if (!validTypes.includes(file.type)) {
      setError('Unsupported file type. Please upload a PDF, DOCX, or TXT file.');
      return;
    }

    if (file.size > 20 * 1024 * 1024) {
      setError('File is too large. Maximum size is 20MB.');
      return;
    }

    setFile(file);
  };

  const handleUpload = async () => {
    if (!file) {
      setError('Please select a file to analyze.');
      return;
    }

    try {
      const formData = new FormData();
      formData.append('file', file);
      formData.append('contract_type', contractType);

      // Note: Assuming backend is running locally on port 8000
      const response = await fetch(`${API_URL}/analyze`, {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        const data = await response.json();
        throw new Error(data.detail || 'Failed to start analysis');
      }

      const { job_id } = await response.json();
      navigate(`/analysis/${job_id}`);
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <div className="animate-fade-in" style={{ maxWidth: '800px', margin: '0 auto' }}>
      <div className="page-header">
        <h1 className="page-title">Upload Contract</h1>
        <p className="page-subtitle">We'll scan for risks, hidden clauses, and exploitative terms.</p>
      </div>

      <div className="card" style={{ padding: '2rem' }}>
        <div 
          style={{ 
            border: `2px dashed ${isDragging ? 'var(--accent-primary)' : 'var(--border-light)'}`,
            borderRadius: 'var(--radius-lg)',
            padding: '4rem 2rem',
            textAlign: 'center',
            backgroundColor: isDragging ? 'var(--accent-glow)' : 'transparent',
            transition: 'all 0.2s ease',
            cursor: 'pointer',
            marginBottom: '2rem'
          }}
          onDragOver={handleDragOver}
          onDragLeave={handleDragLeave}
          onDrop={handleDrop}
          onClick={() => fileInputRef.current.click()}
        >
          <input 
            type="file" 
            ref={fileInputRef} 
            onChange={handleFileChange} 
            style={{ display: 'none' }} 
            accept=".pdf,.docx,.txt"
          />
          
          <div style={{ fontSize: '3rem', marginBottom: '1rem', color: 'var(--accent-primary)' }}>📄</div>
          <h3 style={{ marginBottom: '0.5rem', fontFamily: 'inherit', fontWeight: 600 }}>
            {file ? file.name : 'Drop your contract here'}
          </h3>
          <p style={{ color: 'var(--text-muted)' }}>
            {file ? `${(file.size / 1024 / 1024).toFixed(2)} MB` : 'or click to browse (PDF, DOCX, TXT)'}
          </p>
        </div>

        {error && (
          <div style={{ padding: '1rem', background: 'var(--risk-critical-bg)', color: 'var(--risk-critical)', borderRadius: 'var(--radius-md)', marginBottom: '1.5rem', border: '1px solid rgba(239,68,68,0.2)' }}>
            {error}
          </div>
        )}

        <div style={{ marginBottom: '2rem' }}>
          <label style={{ display: 'block', marginBottom: '0.5rem', fontWeight: 500, color: 'var(--text-secondary)' }}>
            Contract Type (helps AI context)
          </label>
          <select 
            value={contractType} 
            onChange={(e) => setContractType(e.target.value)}
            style={{ 
              width: '100%', 
              padding: '0.75rem', 
              borderRadius: 'var(--radius-md)', 
              background: 'var(--bg-primary)', 
              border: '1px solid var(--border-light)', 
              color: 'var(--text-primary)',
              fontSize: '1rem'
            }}
          >
            <option value="employment">Employment Agreement</option>
            <option value="freelance">Freelance / Contractor Agreement</option>
            <option value="nda">Non-Disclosure Agreement (NDA)</option>
            <option value="saas">SaaS Terms of Service</option>
            <option value="rental">Rental / Lease Agreement</option>
            <option value="other">Other</option>
          </select>
        </div>

        <button 
          className="btn btn-primary" 
          style={{ width: '100%' }}
          onClick={handleUpload}
          disabled={!file}
        >
          Start Analysis →
        </button>
      </div>
    </div>
  );
}

export default Upload;
