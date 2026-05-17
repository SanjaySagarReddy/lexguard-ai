import { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import API_URL from '../api';

function Dashboard() {
  const { jobId } = useParams();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchReport = async () => {
      try {
        const response = await fetch(`${API_URL}/report/${jobId}`);
        if (!response.ok) throw new Error('Failed to fetch report');
        const json = await response.json();
        
        if (json.status === 'complete') {
          setData(json);
        } else {
          setError('Analysis not complete yet');
        }
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    };
    fetchReport();
  }, [jobId]);

  if (loading) return <div style={{ textAlign: 'center', padding: '4rem' }}>Loading dashboard...</div>;
  if (error) return <div style={{ color: 'var(--risk-critical)', padding: '2rem' }}>Error: {error}</div>;
  if (!data || !data.result) return <div>No data available</div>;

  const { result, filename, created_at } = data;
  const { summary, clauses, risk_breakdown } = result;

  const getRiskColorClass = (level) => `badge badge-${level.toLowerCase()}`;

  const downloadReport = async () => {
    try {
      // In a real app we'd trigger a download, here we open in new tab
      window.open(`${API_URL}/report/${jobId}/html`, '_blank');
    } catch (e) {
      console.error("Failed to open report", e);
    }
  };

  return (
    <div className="animate-fade-in">
      <div className="header" style={{ marginBottom: '2rem', paddingBottom: '1rem', flexDirection: 'column', alignItems: 'flex-start', gap: '1rem' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', width: '100%', alignItems: 'center' }}>
          <div>
            <h1 style={{ fontSize: '2rem', marginBottom: '0.25rem' }}>{filename}</h1>
            <div style={{ color: 'var(--text-secondary)', fontSize: '0.875rem' }}>
              Analyzed on {new Date(created_at).toLocaleString()} · {summary.document_type}
            </div>
          </div>
          <button onClick={downloadReport} className="btn btn-primary">
            Export Report (HTML/PDF)
          </button>
        </div>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 2fr', gap: '2rem', marginBottom: '3rem' }}>
        {/* Risk Gauge Panel */}
        <div className="card" style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', textAlign: 'center' }}>
          <h3 style={{ marginBottom: '1.5rem', color: 'var(--text-secondary)', fontFamily: 'inherit', textTransform: 'uppercase', fontSize: '0.875rem', letterSpacing: '1px' }}>
            Overall Risk Level
          </h3>
          
          <div style={{ position: 'relative', width: '160px', height: '160px', display: 'flex', alignItems: 'center', justifyContent: 'center', borderRadius: '50%', background: 'var(--bg-primary)', border: `4px solid var(--risk-${summary.overall_risk_level.toLowerCase()})`, boxShadow: `0 0 20px var(--risk-${summary.overall_risk_level.toLowerCase()}-bg)` }}>
            <div>
              <div style={{ fontSize: '3rem', fontWeight: 700, color: `var(--risk-${summary.overall_risk_level.toLowerCase()})`, lineHeight: 1 }}>
                {summary.overall_risk_score}
              </div>
              <div style={{ fontSize: '0.875rem', color: 'var(--text-muted)' }}>/ 100</div>
            </div>
          </div>
          
          <div style={{ marginTop: '1.5rem', fontSize: '1.25rem', fontWeight: 600, color: `var(--risk-${summary.overall_risk_level.toLowerCase()})`, textTransform: 'uppercase' }}>
            {summary.overall_risk_level}
          </div>
          
          <div style={{ marginTop: '1.5rem', padding: '0.5rem 1rem', background: 'rgba(255,255,255,0.05)', borderRadius: 'var(--radius-md)', border: '1px solid var(--border-light)' }}>
            Recommendation: <strong style={{ color: 'var(--text-primary)' }}>{summary.signing_recommendation.replace(/_/g, ' ')}</strong>
          </div>
        </div>

        {/* Executive Summary & Concerns */}
        <div className="card" style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
          <div>
            <h2 style={{ fontSize: '1.5rem', marginBottom: '0.75rem', color: 'var(--text-primary)' }}>Executive Summary</h2>
            <p style={{ color: 'var(--text-secondary)' }}>{summary.executive_summary}</p>
          </div>
          
          <div style={{ background: 'var(--bg-primary)', padding: '1.5rem', borderRadius: 'var(--radius-md)', border: '1px solid var(--border-light)' }}>
            <h3 style={{ fontSize: '1.125rem', marginBottom: '1rem', color: 'var(--risk-high)', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
              ⚠ Top Concerns
            </h3>
            <ul style={{ paddingLeft: '1.5rem', color: 'var(--text-secondary)', display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
              {summary.top_3_concerns.map((concern, i) => (
                <li key={i}>{concern}</li>
              ))}
            </ul>
          </div>
        </div>
      </div>

      <div style={{ marginBottom: '2rem' }}>
        <h2 style={{ fontSize: '1.75rem', marginBottom: '1.5rem', display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
          Clause-by-Clause Breakdown
          <span style={{ fontSize: '1rem', color: 'var(--text-muted)', fontWeight: 400 }}>{clauses.length} clauses analyzed</span>
        </h2>
        
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
          {clauses.map((clause, i) => (
            <div key={i} className="card" style={{ padding: '0' }}>
              <div style={{ padding: '1.5rem', borderBottom: '1px solid var(--border-light)', display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between', gap: '1rem' }}>
                <div>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', marginBottom: '0.5rem' }}>
                    <span className={getRiskColorClass(clause.risk_level)}>{clause.risk_level} Risk</span>
                    <span style={{ color: 'var(--text-muted)', fontSize: '0.875rem', textTransform: 'uppercase' }}>{clause.category.replace(/_/g, ' ')}</span>
                  </div>
                  <h3 style={{ fontSize: '1.25rem' }}>{clause.title}</h3>
                </div>
                <div style={{ textAlign: 'right' }}>
                  <div style={{ fontSize: '1.5rem', fontWeight: 600, color: `var(--risk-${clause.risk_level.toLowerCase()})` }}>{clause.risk_score}</div>
                  <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Score</div>
                </div>
              </div>
              
              <div style={{ padding: '1.5rem', display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '2rem' }}>
                <div>
                  <h4 style={{ color: 'var(--accent-primary)', fontSize: '0.875rem', textTransform: 'uppercase', letterSpacing: '0.5px', marginBottom: '0.5rem' }}>What this means for you</h4>
                  <p style={{ color: 'var(--text-secondary)' }}>{clause.plain_english}</p>
                  
                  {clause.red_flags && clause.red_flags.length > 0 && (
                    <div style={{ marginTop: '1.5rem' }}>
                      <h4 style={{ color: 'var(--risk-critical)', fontSize: '0.875rem', textTransform: 'uppercase', letterSpacing: '0.5px', marginBottom: '0.5rem' }}>Red Flags</h4>
                      <ul style={{ paddingLeft: '1.5rem', color: 'var(--text-secondary)', fontSize: '0.875rem' }}>
                        {clause.red_flags.map((flag, j) => <li key={j} style={{ marginBottom: '0.25rem' }}>{flag}</li>)}
                      </ul>
                    </div>
                  )}
                </div>
                
                <div style={{ background: 'var(--bg-primary)', padding: '1.25rem', borderRadius: 'var(--radius-md)', border: '1px solid var(--border-light)' }}>
                  <h4 style={{ color: 'var(--accent-primary)', fontSize: '0.875rem', textTransform: 'uppercase', letterSpacing: '0.5px', marginBottom: '0.5rem' }}>Negotiation Tip</h4>
                  <p style={{ color: 'var(--text-secondary)', fontSize: '0.875rem', marginBottom: '1rem', fontStyle: 'italic' }}>
                    "{clause.negotiation_tips[0] || 'Consider asking for clarification on this clause.'}"
                  </p>
                  
                  <h4 style={{ color: 'var(--text-muted)', fontSize: '0.875rem', textTransform: 'uppercase', letterSpacing: '0.5px', marginBottom: '0.5rem' }}>Industry Standard</h4>
                  <p style={{ color: 'var(--text-secondary)', fontSize: '0.875rem' }}>{clause.industry_standard}</p>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

export default Dashboard;
