import { NavLink, useNavigate } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import './Layout.css';

const Layout = ({ children }) => {
    const { user, logout, hasPrivilege, isSuperAdmin, isAdmin } = useAuth();
    const navigate = useNavigate();

    const handleLogout = () => {
        logout();
        navigate('/login');
    };

    const menuItems = [
        { path: '/dashboard', label: 'Dashboard', icon: '📊', show: true },
        { path: '/users', label: 'Users', icon: '👥', show: hasPrivilege('USER_READ') },
        { path: '/roles', label: 'Roles', icon: '🔑', show: hasPrivilege('ROLE_READ') },
        { path: '/instances', label: 'Instances', icon: '🖥️', show: true },
        { path: '/deltas', label: 'Deltas', icon: '📝', show: true },
        { path: '/snapshots', label: 'Snapshots', icon: '📸', show: isAdmin() },
        { path: '/promotions', label: 'Promotions', icon: '🚀', show: isAdmin() },
        { path: '/security', label: 'Security', icon: '🛡️', show: isSuperAdmin() },
        { path: '/audit', label: 'Audit Logs', icon: '📋', show: isSuperAdmin() },
    ];

    return (
        <div className="layout">
            <aside className="sidebar">
                <div className="sidebar-header">
                    <h1>RBAC Admin</h1>
                </div>
                <nav className="sidebar-nav">
                    {menuItems.filter(item => item.show).map(item => (
                        <NavLink
                            key={item.path}
                            to={item.path}
                            className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}
                        >
                            <span className="nav-icon">{item.icon}</span>
                            <span className="nav-label">{item.label}</span>
                        </NavLink>
                    ))}
                </nav>
                <div className="sidebar-footer">
                    <div className="user-info">
                        <span className="user-name">{user?.display_name || user?.email}</span>
                        <span className="user-role">{user?.roles?.[0]?.name || 'User'}</span>
                    </div>
                    <button onClick={handleLogout} className="logout-btn">Logout</button>
                </div>
            </aside>
            <main className="main-content">
                {children}
            </main>
        </div>
    );
};

export default Layout;
