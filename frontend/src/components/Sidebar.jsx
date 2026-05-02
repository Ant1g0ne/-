import './Sidebar.css';

const statusText = {
  checking: '正在检测后端',
  online: '后端已连接',
  offline: '后端未连接',
};

const Sidebar = ({ activeTab, setActiveTab, backendStatus }) => {
  const menuItems = [
    { id: 'dashboard', label: '实时分析面板', icon: '分析' },
    { id: 'history', label: '分析记录', icon: '记录' },
    { id: 'reports', label: '实验报告', icon: '报告' },
    { id: 'settings', label: '模型设置', icon: '设置' },
  ];

  return (
    <aside className="sidebar glass-panel">
      <div className="sidebar-header">
        <div className="logo-icon">NS</div>
        <h2 className="logo-text">Neuro<span className="highlight">Sense</span></h2>
      </div>

      <nav className="sidebar-nav">
        {menuItems.map((item) => (
          <div
            key={item.id}
            className={`nav-item ${activeTab === item.id ? 'active' : ''}`}
            onClick={() => setActiveTab(item.id)}
          >
            <span className="nav-icon">{item.icon}</span>
            <span className="nav-label">{item.label}</span>
            {activeTab === item.id && <div className="active-indicator"></div>}
          </div>
        ))}
      </nav>

      <div className="sidebar-footer">
        <div className={`status-indicator status-${backendStatus}`}>
          <div className="status-dot"></div>
          <span>{statusText[backendStatus]}</span>
        </div>
      </div>
    </aside>
  );
};

export default Sidebar;
