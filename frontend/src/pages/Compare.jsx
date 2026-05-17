import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import API_URL from '../api';

function Compare() {
  const [jobId1, setJobId1] = useState('');
  const [jobId2, setJobId2] = useState('');
  const [comparison, setComparison] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [jobsList, setJobsList] = useState([]);
  const [loadingJobs, setLoadingJobs] = useState(true);

  // Fetch all completed jobs on component mount
  useEffect(() => {
    const fetchJobs = async () => {
      try {
        const response = await fetch(`${API_URL}/jobs`);
        if (!response.ok) throw new Error('Failed to fetch job history');
        const data = await response.json();
        setJobsList(data);
        
        // Auto-select the first two if available
        if (data.length >= 2) {
          setJobId1(data[0].job_id);
          setJobId2(data[1].job_id);
        } else if (data.length === 1) {
          setJobId1(data[0].job_id);
        }
      } catch (err) {
        console.error("Failed to load past jobs", err);
      } finally {
        setLoadingJobs(false);
      }
    };
    
    fetchJobs();
  }, []);

  const handleCompare = async (e) => {
    e.preventDefault();
    if (!jobId1 || !jobId2) {
      setError('Please select two valid contracts');
      return;
    }
    
    if (jobId1 === jobId2) {
      setError('Please select two different contracts to compare.');
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const formData = new URLSearchParams();
      formData.append('job_id_1', jobId1);
      formData.append('job_id_2', jobId2);

      const response = await fetch(`${API_URL}/compare`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/x-www-form-urlencoded',
        },
        body: formData,
      });

      if (!response.ok) {
        const data = await response.json();
        throw new Error(data.detail || 'Failed to compare contracts');
      }

      const data = await response.json();
      setComparison(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="animate-fade-in" style={{ maxWidth: '1000px', margin: '0 auto' }}>
      <div className="page-header">
        <h1 className="page-title">Compare Contracts</h1>
        <p className="page-subtitle">Evaluate two analyzed contracts side by side to find the safer option.</p>
      </div>

      <div className="card" style={{ marginBottom: '3rem', padding: '2rem' }}>
        {loadingJobs ? (
          <div style={{ textAlign: 'center', color: 'var(--text-secondary)' }}>Loading past analyses...</div>
        ) : jobsList.length < 2 ? (
          <div style={{ textAlign: 'center', color: 'var(--risk-high)' }}>
            You need to analyze at least two contracts before you can compare them. <br/>
            <Link to="/upload" style={{ textDecoration: 'underline', color: 'var(--accent-primary)', marginTop: '10px', display: 'inline-block' }}>Go analyze a contract</Link>
          </div>
        ) : (
          <form onSubmit={handleCompare} style={{ display: 'flex', gap: '1rem', alignItems: 'flex-end' }}>
            <div style={{ flex: 1 }}>
              <label style={{ display: 'block', marginBottom: '0.5rem', color: 'var(--text-secondary)' }}>Contract A</label>
              <select 
                value={jobId1} 
                onChange={(e) => setJobId1(e.target.value)}
                style={{ width: '100%', padding: '0.75rem', borderRadius: 'var(--radius-md)', background: 'var(--bg-primary)', border: '1px solid var(--border-light)', color: 'var(--text-primary)' }}
              >
                <option value="">-- Select a contract --</option>
                {jobsList.map(job => (
                  <option key={job.job_id} value={job.job_id}>
                    {job.filename} ({new Date(job.created_at).toLocaleDateString()})
                  </option>
                ))}
              </select>
            </div>
            <div style={{ flex: 1 }}>
              <label style={{ display: 'block', marginBottom: '0.5rem', color: 'var(--text-secondary)' }}>Contract B</label>
              <select 
                value={jobId2} 
                onChange={(e) => setJobId2(e.target.value)}
                style={{ width: '100%', padding: '0.75rem', borderRadius: 'var(--radius-md)', background: 'var(--bg-primary)', border: '1px solid var(--border-light)', color: 'var(--text-primary)' }}
              >
                <option value="">-- Select a contract --</option>
                {jobsList.map(job => (
                  <option key={job.job_id} value={job.job_id}>
                    {job.filename} ({new Date(job.created_at).toLocaleDateString()})
                  </option>
                ))}
              </select>
            </div>
            <button type="submit" className="btn btn-primary" disabled={loading || !jobId1 || !jobId2}>
              {loading ? 'Comparing...' : 'Compare'}
            </button>
          </form>
        )}
        {error && <div style={{ marginTop: '1rem', color: 'var(--risk-critical)', padding: '1rem', background: 'var(--risk-critical-bg)', borderRadius: 'var(--radius-sm)' }}>{error}</div>}
      </div>

      {comparison && (
        <div className="animate-fade-in">
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '2rem', marginBottom: '2rem' }}>
            <div className="card" style={{ textAlign: 'center', border: comparison.recommendation.includes(comparison.contract_a.filename) ? '2px solid var(--risk-low)' : '1px solid var(--border-light)' }}>
              <h3 style={{ marginBottom: '0.5rem', color: 'var(--text-secondary)' }}>Contract A</h3>
              <div style={{ fontSize: '1.25rem', marginBottom: '1.5rem' }}>{comparison.contract_a.filename}</div>
              <div style={{ fontSize: '3rem', fontWeight: 700, color: `var(--risk-${comparison.contract_a.overall_level.toLowerCase()})` }}>
                {comparison.contract_a.overall_score}
              </div>
              <div style={{ textTransform: 'uppercase', color: `var(--risk-${comparison.contract_a.overall_level.toLowerCase()})` }}>
                {comparison.contract_a.overall_level} Risk
              </div>
            </div>
            
            <div className="card" style={{ textAlign: 'center', border: comparison.recommendation.includes(comparison.contract_b.filename) ? '2px solid var(--risk-low)' : '1px solid var(--border-light)' }}>
              <h3 style={{ marginBottom: '0.5rem', color: 'var(--text-secondary)' }}>Contract B</h3>
              <div style={{ fontSize: '1.25rem', marginBottom: '1.5rem' }}>{comparison.contract_b.filename}</div>
              <div style={{ fontSize: '3rem', fontWeight: 700, color: `var(--risk-${comparison.contract_b.overall_level.toLowerCase()})` }}>
                {comparison.contract_b.overall_score}
              </div>
              <div style={{ textTransform: 'uppercase', color: `var(--risk-${comparison.contract_b.overall_level.toLowerCase()})` }}>
                {comparison.contract_b.overall_level} Risk
              </div>
            </div>
          </div>

          <div className="card" style={{ marginBottom: '2rem', background: 'var(--bg-tertiary)' }}>
            <h3 style={{ marginBottom: '0.5rem', color: 'var(--accent-primary)' }}>AI Recommendation</h3>
            <p style={{ fontSize: '1.125rem' }}>{comparison.recommendation}</p>
          </div>

          <div className="card" style={{ padding: 0, overflow: 'hidden' }}>
            <table style={{ width: '100%', borderCollapse: 'collapse' }}>
              <thead>
                <tr style={{ background: 'var(--bg-tertiary)', textAlign: 'left' }}>
                  <th style={{ padding: '1rem 1.5rem', color: 'var(--text-secondary)' }}>Category</th>
                  <th style={{ padding: '1rem 1.5rem', color: 'var(--text-secondary)' }}>Contract A Score</th>
                  <th style={{ padding: '1rem 1.5rem', color: 'var(--text-secondary)' }}>Contract B Score</th>
                  <th style={{ padding: '1rem 1.5rem', color: 'var(--text-secondary)' }}>Winner</th>
                </tr>
              </thead>
              <tbody>
                {comparison.category_comparison.map((cat, i) => (
                  <tr key={i} style={{ borderTop: '1px solid var(--border-light)' }}>
                    <td style={{ padding: '1rem 1.5rem', fontWeight: 500 }}>{cat.category}</td>
                    <td style={{ padding: '1rem 1.5rem', color: `var(--risk-${cat.score_a > 50 ? 'high' : 'low'})` }}>{cat.score_a}</td>
                    <td style={{ padding: '1rem 1.5rem', color: `var(--risk-${cat.score_b > 50 ? 'high' : 'low'})` }}>{cat.score_b}</td>
                    <td style={{ padding: '1rem 1.5rem' }}>
                      {cat.better === 'A' && <span className="badge badge-low">A is safer</span>}
                      {cat.better === 'B' && <span className="badge badge-low">B is safer</span>}
                      {cat.better === 'Equal' && <span className="badge badge-neutral">Tie</span>}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}

export default Compare;
