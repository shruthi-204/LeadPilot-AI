import { useState } from 'react';
import {
  LayoutDashboard, Users, BrainCircuit, Megaphone,
  CalendarCheck, ChartNoAxesCombined, Settings, Search,
  Bell, Plus, ArrowUpRight, ArrowDownRight,
  MoreHorizontal, Target, TrendingUp, UserCheck,
  Clock, Sparkles, ChevronDown, X, Mail, Building2
} from 'lucide-react';
import './App.css';

const navigation = [
  { name: 'Dashboard', icon: LayoutDashboard },
  { name: 'Leads', icon: Users },
  { name: 'AI Insights', icon: BrainCircuit },
  { name: 'Campaigns', icon: Megaphone },
  { name: 'Follow-ups', icon: CalendarCheck },
  { name: 'Analytics', icon: ChartNoAxesCombined },
];

const initialLeads = [
  { name: 'Olivia Rhye', email: 'olivia@acme.com', company: 'Acme Inc.', enquiry: 'Interested in learning more about our services.', score: 94, status: 'Qualified', initials: 'OR' },
  { name: 'Phoenix Baker', email: 'phoenix@tech.com', company: 'TechFlow', enquiry: 'Looking for a product demonstration.', score: 87, status: 'Contacted', initials: 'PB' },
  { name: 'Lana Steiner', email: 'lana@cloud.com', company: 'CloudNine', enquiry: 'Wants information about pricing.', score: 76, status: 'New', initials: 'LS' },
  { name: 'Demi Wilkinson', email: 'demi@studio.com', company: 'Studio Co.', enquiry: 'Interested in discussing a business partnership.', score: 91, status: 'Qualified', initials: 'DW' },
];

const leadMenuItemStyle = {
  display: 'block', width: '100%', padding: '9px 10px',
  textAlign: 'left', border: 'none', borderRadius: 6,
  background: '#ffffff', color: '#1f2937', cursor: 'pointer',
  fontSize: 13,
};

function App() {
  const [active, setActive] = useState('Dashboard');
  const [search, setSearch] = useState('');
  const [leads, setLeads] = useState(initialLeads);
  const [showHighValueOnly, setShowHighValueOnly] = useState(false);
  const [showLeadForm, setShowLeadForm] = useState(false);
  const [openLeadMenu, setOpenLeadMenu] = useState(null);
  const [showWorkspaceMenu, setShowWorkspaceMenu] = useState(false);
  const [showDateRangeMenu, setShowDateRangeMenu] = useState(false);
  const [dateRange, setDateRange] = useState('Last 7 Days');
  const [selectedPlan, setSelectedPlan] = useState('Free Plan');
  const [profileName, setProfileName] = useState('John Doe');
  const [profileEmail, setProfileEmail] = useState('john.doe@example.com');
  const [workspaceName, setWorkspaceName] = useState('LeadPilot Workspace');
  const [emailNotifications, setEmailNotifications] = useState(true);
  const [weeklyReports, setWeeklyReports] = useState(true);
  const [formData, setFormData] = useState({
    name: '', email: '', company: '', enquiry: '',
  });

  const stats = [
    { title: 'Total Leads', value: '2,450', change: '+12.8%', icon: Users, note: 'vs last month' },
    { title: 'Qualified Leads', value: '1,240', change: '+8.2%', icon: UserCheck, note: 'vs last month' },
    { title: 'Conversion Rate', value: '24.8%', change: '+4.3%', icon: Target, note: 'vs last month' },
    { title: 'Pending Follow-ups', value: '48', change: '-2.4%', icon: Clock, note: 'vs last month' },
  ];

  const chartRanges = {
    'Last 7 Days': { total: '1,842', change: '14.5%', labels: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'], values: [35, 48, 42, 63, 54, 78, 92] },
    'Last 30 Days': { total: '6,420', change: '18.2%', labels: ['Week 1', 'Week 2', 'Week 3', 'Week 4'], values: [42, 58, 51, 88] },
    'Last 90 Days': { total: '18,760', change: '22.7%', labels: ['Month 1', 'Month 2', 'Month 3'], values: [38, 66, 91] },
  };
  const activeChart = chartRanges[dateRange];
  const chartCoordinates = activeChart.values.map((value, index) => ({
    x: (index / (activeChart.values.length - 1)) * 650,
    y: 160 - value * 1.5,
  }));
  const chartLinePath = chartCoordinates.map((point, index) =>
    `${index === 0 ? 'M' : 'L'}${point.x} ${point.y}`).join(' ');
  const chartAreaPath = `${chartLinePath} L650 180 L0 180 Z`;

  const filteredLeads = leads.filter(lead =>
    (!showHighValueOnly || lead.score > 90) &&
    `${lead.name} ${lead.company} ${lead.email} ${lead.enquiry || ''}`
      .toLowerCase().includes(search.toLowerCase())
  );

  const handleAddLead = (e) => {
    e.preventDefault();
    const newLead = {
      ...formData,
      score: 0,
      status: 'New',
      initials: formData.name.trim().split(/\s+/)
        .map(word => word[0]).join('').toUpperCase().slice(0, 2),
    };
    setLeads(prev => [newLead, ...prev]);
    setFormData({ name: '', email: '', company: '', enquiry: '' });
    setShowLeadForm(false);
    setSearch('');
    setShowHighValueOnly(false);
    setActive('Leads');
  };

  const editLead = (lead) => {
    const name = window.prompt('Edit lead name:', lead.name);
    if (name === null || !name.trim()) return setOpenLeadMenu(null);
    const email = window.prompt('Edit email:', lead.email);
    if (email === null || !email.trim()) return setOpenLeadMenu(null);
    const company = window.prompt('Edit company:', lead.company);
    if (company === null || !company.trim()) return setOpenLeadMenu(null);
    const enquiry = window.prompt('Edit customer enquiry:', lead.enquiry || '');
    if (enquiry !== null) {
      setLeads(previous => previous.map(item => item.email === lead.email ? {
        ...item,
        name: name.trim(),
        email: email.trim(),
        company: company.trim(),
        enquiry: enquiry.trim(),
        initials: name.trim().split(/\s+/).map(word => word[0]).join('').toUpperCase().slice(0, 2),
      } : item));
    }
    setOpenLeadMenu(null);
  };

  const renderLeadTable = () => (
    <div className="table-wrap">
      <table>
        <thead>
          <tr><th>NAME</th><th>COMPANY</th><th>AI SCORE</th><th>STATUS</th><th>ACTION</th></tr>
        </thead>
        <tbody>
          {filteredLeads.map(lead => (
            <tr key={lead.email}>
              <td>
                <div className="lead-person">
                  <div className="lead-avatar">{lead.initials}</div>
                  <div><strong>{lead.name}</strong><small>{lead.email}</small></div>
                </div>
              </td>
              <td>{lead.company}</td>
              <td><span className="score">{lead.score}</span></td>
              <td><span className={`status ${lead.status.toLowerCase()}`}>{lead.status}</span></td>
              <td>
                <div style={{ position: 'relative', display: 'inline-block' }}>
                  <button type="button" className="more-button"
                    aria-label={`More actions for ${lead.name}`}
                    aria-expanded={openLeadMenu === lead.email}
                    onClick={() => setOpenLeadMenu(openLeadMenu === lead.email ? null : lead.email)}>
                    <MoreHorizontal size={19} />
                  </button>
                  {openLeadMenu === lead.email && (
                    <div style={{
                      position: 'absolute', right: 0, top: 'calc(100% + 6px)',
                      minWidth: 145, padding: 6, background: '#ffffff',
                      border: '1px solid #e5e7eb', borderRadius: 9,
                      boxShadow: '0 8px 24px rgba(0,0,0,0.12)', zIndex: 30,
                    }}>
                      <button type="button" style={leadMenuItemStyle} onClick={() => {
                        window.alert(`Lead Details\n\nName: ${lead.name}\nEmail: ${lead.email}\nCompany: ${lead.company}\nEnquiry: ${lead.enquiry || 'No enquiry added'}\nAI Score: ${lead.score}\nStatus: ${lead.status}`);
                        setOpenLeadMenu(null);
                      }}>View details</button>
                      <button type="button" style={leadMenuItemStyle} onClick={() => editLead(lead)}>Edit lead</button>
                      <button type="button" style={{ ...leadMenuItemStyle, color: '#dc2626' }} onClick={() => {
                        if (window.confirm(`Delete ${lead.name}?`)) {
                          setLeads(previous => previous.filter(item => item.email !== lead.email));
                        }
                        setOpenLeadMenu(null);
                      }}>Delete lead</button>
                    </div>
                  )}
                </div>
              </td>
            </tr>
          ))}
          {filteredLeads.length === 0 && (
            <tr><td colSpan="5" className="empty-state">No matching leads found.</td></tr>
          )}
        </tbody>
      </table>
    </div>
  );

  const renderDashboard = () => (
    <>
      <section className="welcome-row">
        <div>
          <p className="date-label">MONDAY, DECEMBER 08, 2026</p>
          <h1>Good morning, {profileName.split(/\s+/)[0]} <span>👋</span></h1>
          <p className="welcome-subtitle">Here's what's happening with your leads today.</p>
        </div>
        <button className="primary-button" onClick={() => setShowLeadForm(true)}><Plus size={18} /> Add New Lead</button>
      </section>

      <section className="stats-grid">
        {stats.map((stat, index) => {
          const Icon = stat.icon;
          return (
            <article className="stat-card" key={stat.title}>
              <div className="stat-top"><span>{stat.title}</span><div className="stat-icon"><Icon size={19} /></div></div>
              <h2>{stat.value}</h2>
              <div className="stat-bottom">
                <span className={index === 3 ? 'negative-change' : 'positive-change'}>
                  {index === 3 ? <ArrowDownRight size={15} /> : <ArrowUpRight size={15} />}{stat.change}
                </span>
                <span>{stat.note}</span>
              </div>
            </article>
          );
        })}
      </section>

      <section className="content-grid">
        <article className="panel analytics-panel">
          <div className="panel-header">
            <div><h3>Lead Overview</h3><p>Track your lead generation performance</p></div>
            <div style={{ position: 'relative' }}>
              <button type="button" className="select-button" onClick={() => setShowDateRangeMenu(!showDateRangeMenu)} aria-expanded={showDateRangeMenu}>
                {dateRange} <ChevronDown size={15} />
              </button>
              {showDateRangeMenu && (
                <div style={{
                  position: 'absolute', top: 'calc(100% + 7px)', right: 0,
                  minWidth: 155, padding: 6, background: '#ffffff',
                  border: '1px solid #e5e7eb', borderRadius: 9,
                  boxShadow: '0 8px 24px rgba(0,0,0,0.12)', zIndex: 20,
                }}>
                  {Object.keys(chartRanges).map(option => (
                    <button type="button" key={option} onClick={() => {
                      setDateRange(option); setShowDateRangeMenu(false);
                    }} style={{
                      display: 'block', width: '100%', padding: '9px 10px',
                      textAlign: 'left', border: 'none', borderRadius: 6,
                      cursor: 'pointer', background: dateRange === option ? '#eaf4ee' : '#ffffff',
                      color: dateRange === option ? '#17623e' : '#1f2937',
                      fontWeight: dateRange === option ? 700 : 500,
                    }}>{option}</button>
                  ))}
                </div>
              )}
            </div>
          </div>
          <div className="chart-summary">
            <strong>{activeChart.total}</strong>
            <span className="positive-change"><ArrowUpRight size={15} /> {activeChart.change}</span>
            <small> leads generated</small>
          </div>
          <div className="chart">
            <div className="chart-grid">
              {[100, 75, 50, 25, 0].map(v => <div className="chart-line" key={v}><span>{v * 10}</span></div>)}
            </div>
            <svg viewBox="0 0 650 180" preserveAspectRatio="none" className="chart-svg">
              <defs><linearGradient id="chartFill" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stopColor="#39865b" stopOpacity=".24" />
                <stop offset="100%" stopColor="#39865b" stopOpacity="0" />
              </linearGradient></defs>
              <path d={chartAreaPath} fill="url(#chartFill)" />
              <path d={chartLinePath} fill="none" stroke="#39865b" strokeWidth="3" vectorEffect="non-scaling-stroke" />
            </svg>
          </div>
          <div className="chart-days">{activeChart.labels.map(label => <span key={label}>{label}</span>)}</div>
        </article>

        <article className="panel ai-panel">
          <div className="ai-heading">
            <div className="ai-icon"><Sparkles size={19} /></div>
            <div><h3>AI Insights</h3><p>Smart recommendations</p></div>
          </div>
          <div className="insight">
            <span className="insight-tag">OPPORTUNITY</span>
            <h4>High-value leads detected</h4>
            <p>12 leads have an AI score above 90. They're ready for personalized outreach.</p>
            <button onClick={() => setActive('AI Insights')}>View insights <ArrowUpRight size={15} /></button>
          </div>
          <div className="insight-footer"><TrendingUp size={18} /><span>Your lead quality improved by <strong>18%</strong> this week.</span></div>
        </article>
      </section>

      <section className="panel leads-panel">
        <div className="panel-header">
          <div><h3>Recent Leads</h3><p>Manage and track your latest prospects</p></div>
          <button className="view-all" onClick={() => setActive('Leads')}>View all leads <ArrowUpRight size={15} /></button>
        </div>
        {renderLeadTable()}
        {showHighValueOnly && <button className="select-button" onClick={() => setShowHighValueOnly(false)} style={{ marginBottom: 15 }}>Show All Leads</button>}
      </section>
    </>
  );

  const renderPage = () => {
    switch (active) {
      case 'Dashboard':
        return renderDashboard();

      case 'Leads':
        return (
          <>
            <section className="welcome-row">
              <div><p className="date-label">WORKSPACE</p><h1>Manage Your Leads</h1><p className="welcome-subtitle">View, search and manage all your prospects.</p></div>
              <button className="primary-button" onClick={() => setShowLeadForm(true)}><Plus size={18} /> Add New Lead</button>
            </section>
            <section className="panel leads-panel">
              <div className="panel-header">
                <div><h3>{showHighValueOnly ? 'High-Value Leads' : 'All Leads'} ({filteredLeads.length})</h3><p>Your complete list of prospects</p></div>
              </div>
              {showHighValueOnly && <button className="select-button" onClick={() => setShowHighValueOnly(false)} style={{ marginBottom: 15 }}>Show All Leads</button>}
              {renderLeadTable()}
            </section>
          </>
        );

      case 'AI Insights':
        return (
          <>
            <section className="welcome-row">
              <div><p className="date-label">INTELLIGENCE CENTER</p><h1>AI Insights ✨</h1><p className="welcome-subtitle">Discover opportunities and improve lead quality.</p></div>
            </section>
            <section className="stats-grid">
              <article className="stat-card"><div className="stat-top"><span>High-value Leads</span><Sparkles size={20} /></div><h2>12</h2><p>Leads with scores above 90</p></article>
              <article className="stat-card"><div className="stat-top"><span>Average Lead Score</span><Target size={20} /></div><h2>87</h2><p>Across your sample leads</p></article>
            </section>
            <section className="panel" style={{ padding: 25 }}>
              <h3>Smart Recommendations</h3>
              <div className="insight">
                <span className="insight-tag">OPPORTUNITY</span>
                <h4>Prioritize high-value prospects</h4>
                <p>Focus on qualified prospects and personalize your outreach to improve engagement.</p>
                <button className="primary-button" style={{ color: '#e8f1e8', backgroundColor: '#166534' }} onClick={() => {
                  setShowHighValueOnly(true); setSearch(''); setActive('Leads');
                }}>View High-Value Leads</button>
              </div>
            </section>
          </>
        );

      case 'Campaigns':
        return (
          <>
            <section className="welcome-row">
              <div><p className="date-label">MARKETING WORKSPACE</p><h1>Campaigns</h1><p className="welcome-subtitle">Organize and monitor your marketing campaigns.</p></div>
              <button className="primary-button" onClick={() => alert('Campaign creation will be added next.')}><Plus size={18} /> New Campaign</button>
            </section>
            <section className="stats-grid">
              <article className="stat-card"><span>Active Campaigns</span><h2>04</h2></article>
              <article className="stat-card"><span>Total Reach</span><h2>8,450</h2></article>
              <article className="stat-card"><span>Engagement</span><h2>32.5%</h2></article>
            </section>
            <section className="panel" style={{ padding: 25 }}>
              <h3>Your Campaigns</h3><p>Product Launch Campaign — Active</p><p>Welcome Email Campaign — Active</p><p>Winter Promotion — Draft</p>
            </section>
          </>
        );

      case 'Follow-ups':
        return (
          <>
            <section className="welcome-row">
              <div><p className="date-label">SCHEDULE</p><h1>Follow-ups</h1><p className="welcome-subtitle">Keep track of your upcoming prospect conversations.</p></div>
            </section>
            <section className="stats-grid">
              <article className="stat-card"><span>Pending Follow-ups</span><h2>48</h2></article>
              <article className="stat-card"><span>Completed</span><h2>26</h2></article>
              <article className="stat-card"><span>Overdue</span><h2>05</h2></article>
            </section>
            <section className="panel" style={{ padding: 25 }}>
              <h3>Upcoming Follow-ups</h3>
              {leads.slice(0, 3).map((lead, index) => (
                <div key={lead.email} style={{ padding: 15, borderBottom: '1px solid #eee', display: 'flex', justifyContent: 'space-between', gap: 10 }}>
                  <div><strong>{lead.name}</strong><p>{lead.company}</p></div><span>{index + 1} day(s)</span>
                </div>
              ))}
            </section>
          </>
        );

      case 'Analytics':
        return (
          <>
            <section className="welcome-row">
              <div><p className="date-label">PERFORMANCE CENTER</p><h1>Analytics</h1><p className="welcome-subtitle">Understand your lead generation performance.</p></div>
            </section>
            <section className="stats-grid">
              {stats.map(stat => <article className="stat-card" key={stat.title}><div className="stat-top"><span>{stat.title}</span></div><h2>{stat.value}</h2><p>{stat.note}</p></article>)}
            </section>
            <section className="panel" style={{ padding: 25 }}>
              <h3>Lead Generation Report</h3>
              <p>Total sample leads: {leads.length}</p>
              <p>Qualified leads: {leads.filter(l => l.status === 'Qualified').length}</p>
              <p>New leads: {leads.filter(l => l.status === 'New').length}</p>
              <p>Contacted leads: {leads.filter(l => l.status === 'Contacted').length}</p>
            </section>
          </>
        );

      case 'Settings':
        return (
          <>
            <section className="welcome-row">
              <div><p className="date-label">WORKSPACE PREFERENCES</p><h1>Settings</h1><p className="welcome-subtitle">Manage your profile, workspace, plan and notifications.</p></div>
              <button className="primary-button" type="button" onClick={() => alert('Your settings are saved for this session.')}>Save Changes</button>
            </section>

            <section style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: 20, marginBottom: 20 }}>
              <article className="panel" style={{ padding: 24 }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 18 }}>
                  <div><h3 style={{ margin: 0 }}>Profile Settings</h3><p style={{ margin: '5px 0 0', color: '#64748b', fontSize: 13 }}>Your personal account information</p></div><Users size={21} />
                </div>
                <label style={{ display: 'block', fontSize: 13, fontWeight: 600, marginBottom: 6 }}>Full Name</label>
                <input value={profileName} onChange={e => setProfileName(e.target.value)} style={{ width: '100%', boxSizing: 'border-box', padding: 11, border: '1px solid #dbe2e8', borderRadius: 8, marginBottom: 14 }} />
                <label style={{ display: 'block', fontSize: 13, fontWeight: 600, marginBottom: 6 }}>Email Address</label>
                <input type="email" value={profileEmail} onChange={e => setProfileEmail(e.target.value)} style={{ width: '100%', boxSizing: 'border-box', padding: 11, border: '1px solid #dbe2e8', borderRadius: 8, marginBottom: 14 }} />
                <p style={{ margin: 0, color: '#64748b', fontSize: 13 }}><strong>Role:</strong> Admin</p>
              </article>

              <article className="panel" style={{ padding: 24 }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 18 }}>
                  <div><h3 style={{ margin: 0 }}>Workspace Settings</h3><p style={{ margin: '5px 0 0', color: '#64748b', fontSize: 13 }}>Customize your workspace details</p></div><Building2 size={21} />
                </div>
                <label style={{ display: 'block', fontSize: 13, fontWeight: 600, marginBottom: 6 }}>Workspace Name</label>
                <input value={workspaceName} onChange={e => setWorkspaceName(e.target.value)} style={{ width: '100%', boxSizing: 'border-box', padding: 11, border: '1px solid #dbe2e8', borderRadius: 8, marginBottom: 14 }} />
                <p style={{ margin: '0 0 8px', color: '#64748b', fontSize: 13 }}>Workspace members</p><strong>1 member</strong>
                <p style={{ margin: '8px 0 0', color: '#64748b', fontSize: 12 }}>Invite and manage team members from your workspace administration area.</p>
              </article>

              <article className="panel" style={{ padding: 24 }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 18 }}>
                  <div><h3 style={{ margin: 0 }}>Plan & Billing</h3><p style={{ margin: '5px 0 0', color: '#64748b', fontSize: 13 }}>Review your current workspace plan</p></div><Target size={21} />
                </div>
                <div style={{ padding: 16, borderRadius: 10, background: '#eaf4ee', marginBottom: 14 }}>
                  <span style={{ color: '#17623e', fontSize: 12, fontWeight: 700 }}>CURRENT PLAN</span>
                  <h2 style={{ margin: '5px 0', color: '#173c2c' }}>{selectedPlan}</h2>
                  <p style={{ margin: 0, color: '#475569', fontSize: 13 }}>{selectedPlan === 'Premium' ? 'Premium workspace features selected.' : 'Basic workspace features.'}</p>
                </div>
                <p style={{ color: '#64748b', fontSize: 13, margin: '0 0 12px' }}>Change your plan using the LeadPilot Workspace menu in the sidebar.</p>
                <button type="button" onClick={() => setShowWorkspaceMenu(true)} style={{ border: '1px solid #39865b', color: '#17623e', background: '#fff', borderRadius: 8, padding: '10px 13px', cursor: 'pointer', fontWeight: 600 }}>Choose a Plan</button>
              </article>

              <article className="panel" style={{ padding: 24 }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 18 }}>
                  <div><h3 style={{ margin: 0 }}>Notifications</h3><p style={{ margin: '5px 0 0', color: '#64748b', fontSize: 13 }}>Choose which updates you receive</p></div><Bell size={21} />
                </div>
                <label style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: 12, padding: '12px 0', borderBottom: '1px solid #edf0f2', fontSize: 14 }}>
                  <span><strong>Email notifications</strong><small style={{ display: 'block', color: '#64748b', marginTop: 3 }}>Receive updates about lead activity</small></span>
                  <input type="checkbox" checked={emailNotifications} onChange={e => setEmailNotifications(e.target.checked)} />
                </label>
                <label style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: 12, padding: '12px 0', fontSize: 14 }}>
                  <span><strong>Weekly reports</strong><small style={{ display: 'block', color: '#64748b', marginTop: 3 }}>Get a weekly performance summary</small></span>
                  <input type="checkbox" checked={weeklyReports} onChange={e => setWeeklyReports(e.target.checked)} />
                </label>
              </article>

              <article className="panel" style={{ padding: 24 }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 12 }}><Settings size={21} /><h3 style={{ margin: 0 }}>Security & Account</h3></div>
                <p style={{ color: '#64748b', fontSize: 13, lineHeight: 1.6 }}>Keep your account details up to date. Password management, two-factor authentication and team access controls can be connected here as the project grows.</p>
                <div style={{ padding: 12, borderRadius: 8, background: '#f8fafc', color: '#475569', fontSize: 13 }}>Account status: <strong style={{ color: '#17623e' }}>Active</strong></div>
              </article>
            </section>
          </>
        );

      default:
        return <h2>Page not found</h2>;
    }
  };

  return (
    <div className="app-layout">
      <aside className="sidebar">
        <div className="brand"><div className="brand-icon"><Target size={23} /></div><span>LeadPilot<span className="brand-ai"> AI</span></span></div>

        <div style={{ position: 'relative' }}>
          <button type="button" className="workspace" onClick={() => setShowWorkspaceMenu(!showWorkspaceMenu)} style={{ width: '100%', cursor: 'pointer', textAlign: 'left', display: 'flex', alignItems: 'center', gap: 12 }}>
            <div className="workspace-avatar">LP</div>
            <div style={{ flex: 1 }}><strong>{workspaceName}</strong><small>{selectedPlan}</small></div>
            <ChevronDown size={16} />
          </button>

          {showWorkspaceMenu && (
            <div style={{ position: 'absolute', top: 'calc(100% + 8px)', left: 0, width: '260px', maxWidth: 'calc(100vw - 40px)', backgroundColor: '#ffffff', color: '#1f2937', padding: '20px', border: '1px solid #e5e7eb', borderRadius: '12px', zIndex: 100, boxShadow: '0 8px 25px rgba(0,0,0,0.15)', fontSize: '14px', lineHeight: '1.6' }}>
              <h3 style={{ color: '#173c2c', fontSize: '17px', margin: '0 0 12px', fontWeight: 700 }}>{workspaceName}</h3>
              <p style={{ color: '#374151', margin: '0 0 9px', fontSize: '13px', fontWeight: 600 }}>Choose your workspace plan</p>
              <div style={{ display: 'grid', gap: 8, marginBottom: 14 }}>
                {[{ name: 'Free Plan', detail: 'Basic workspace features' }, { name: 'Premium', detail: 'Unlock premium workspace features' }].map(plan => (
                  <button type="button" key={plan.name} onClick={() => setSelectedPlan(plan.name)} style={{ width: '100%', padding: '11px 12px', textAlign: 'left', background: selectedPlan === plan.name ? '#eaf4ee' : '#ffffff', color: '#1f2937', border: selectedPlan === plan.name ? '1px solid #39865b' : '1px solid #e5e7eb', borderRadius: 8, cursor: 'pointer' }}>
                    <span style={{ display: 'flex', justifyContent: 'space-between', gap: 8 }}><strong style={{ color: selectedPlan === plan.name ? '#17623e' : '#1f2937' }}>{plan.name}</strong>{selectedPlan === plan.name && <span style={{ color: '#17623e', fontSize: 12 }}>Selected</span>}</span>
                    <span style={{ display: 'block', color: '#64748b', fontSize: 12, marginTop: 3 }}>{plan.detail}</span>
                  </button>
                ))}
              </div>
              <p style={{ color: '#374151', margin: '0 0 15px', fontSize: '13px' }}>Manage your workspace preferences and account settings.</p>
              <button type="button" onClick={() => { setShowWorkspaceMenu(false); setActive('Settings'); }} style={{ width: '100%', padding: '10px', backgroundColor: '#14613e', color: '#ffffff', border: 'none', borderRadius: '7px', cursor: 'pointer', fontWeight: 600, fontSize: '13px' }}>Workspace Settings</button>
              <button type="button" onClick={() => setShowWorkspaceMenu(false)} style={{ width: '100%', padding: '10px', marginTop: '8px', backgroundColor: '#f3f4f6', color: '#374151', border: '1px solid #e5e7eb', borderRadius: '7px', cursor: 'pointer', fontSize: '13px' }}>Close</button>
            </div>
          )}
        </div>

        <p className="nav-label">WORKSPACE</p>
        <nav className="nav-menu">
          {navigation.map(item => {
            const Icon = item.icon;
            return <button key={item.name} className={`nav-item ${active === item.name ? 'active' : ''}`} onClick={() => setActive(item.name)}><Icon size={19} /><span>{item.name}</span></button>;
          })}
        </nav>

        <div className="sidebar-bottom">
          <button className={`nav-item ${active === 'Settings' ? 'active' : ''}`} onClick={() => setActive('Settings')}><Settings size={19} /><span>Settings</span></button>
          <div className="profile"><div className="profile-avatar">JD</div><div className="profile-info"><strong>{profileName}</strong><small>Admin</small></div><MoreHorizontal size={19} /></div>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div className="breadcrumb">Workspace <span>/</span> <strong>{active}</strong></div>
          <div className="top-actions">
            <div className="search-box"><Search size={17} /><input placeholder="Search leads..." value={search} onChange={e => setSearch(e.target.value)} /><kbd>⌘ K</kbd></div>
            <button className="notification" onClick={() => setActive('Follow-ups')} aria-label="View follow-ups"><Bell size={19} /><i /></button>
            <div className="top-avatar">{profileName.split(/\s+/).map(part => part[0]).join('').slice(0, 2).toUpperCase()}</div>
          </div>
        </header>

        <div className="dashboard">
          {renderPage()}
          <footer className="footer">© 2026 LeadPilot AI. Smarter leads, better relationships.</footer>
        </div>

        {showLeadForm && (
          <div onClick={() => setShowLeadForm(false)} style={{ position: 'fixed', inset: 0, background: 'rgba(0,0,0,0.45)', display: 'flex', justifyContent: 'center', alignItems: 'center', zIndex: 1000, padding: 15 }}>
            <form onSubmit={handleAddLead} onClick={e => e.stopPropagation()} style={{ background: '#ffffff', color: '#1f2937', padding: 30, borderRadius: 15, width: 'min(430px, 100%)', maxHeight: '90vh', overflowY: 'auto', boxShadow: '0 15px 50px rgba(0,0,0,0.2)' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 20 }}>
                <h2 style={{ margin: 0 }}>Add New Lead</h2>
                <button type="button" onClick={() => setShowLeadForm(false)} aria-label="Close form"><X size={20} /></button>
              </div>

              <label style={{ display: 'block', marginBottom: 6 }}>Full Name</label>
              <div style={{ display: 'flex', alignItems: 'center', gap: 8, border: '1px solid #ddd', padding: 10, borderRadius: 8, marginBottom: 15 }}>
                <Users size={18} />
                <input required placeholder="Enter full name" value={formData.name} onChange={e => setFormData({ ...formData, name: e.target.value })} style={{ border: 'none', outline: 'none', width: '100%' }} />
              </div>

              <label style={{ display: 'block', marginBottom: 6 }}>Email Address</label>
              <div style={{ display: 'flex', alignItems: 'center', gap: 8, border: '1px solid #ddd', padding: 10, borderRadius: 8, marginBottom: 15 }}>
                <Mail size={18} />
                <input required type="email" placeholder="Enter email address" value={formData.email} onChange={e => setFormData({ ...formData, email: e.target.value })} style={{ border: 'none', outline: 'none', width: '100%' }} />
              </div>

              <label style={{ display: 'block', marginBottom: 6 }}>Company</label>
              <div style={{ display: 'flex', alignItems: 'center', gap: 8, border: '1px solid #ddd', padding: 10, borderRadius: 8, marginBottom: 20 }}>
                <Building2 size={18} />
                <input required placeholder="Enter company name" value={formData.company} onChange={e => setFormData({ ...formData, company: e.target.value })} style={{ border: 'none', outline: 'none', width: '100%' }} />
              </div>

              <label style={{ display: 'block', marginBottom: 6 }}>Lead Enquiry</label>
              <textarea required placeholder="Enter customer's enquiry or query..." value={formData.enquiry} onChange={e => setFormData({ ...formData, enquiry: e.target.value })} rows={4} style={{ width: '100%', padding: 10, border: '1px solid #ddd', borderRadius: 8, outline: 'none', resize: 'vertical', marginBottom: 20, boxSizing: 'border-box', fontFamily: 'inherit' }} />

              <div style={{ display: 'flex', gap: 10, justifyContent: 'flex-end' }}>
                <button type="button" onClick={() => setShowLeadForm(false)}>Cancel</button>
                <button type="submit" className="primary-button"><Plus size={16} /> Save Lead</button>
              </div>
            </form>
          </div>
        )}
      </main>
    </div>
  );
}

export default App;
