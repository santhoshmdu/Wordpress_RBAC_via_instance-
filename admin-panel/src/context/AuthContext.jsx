import { createContext, useContext, useState, useEffect } from 'react';
import { authApi } from '../api/auth';

const AuthContext = createContext(null);

export const AuthProvider = ({ children }) => {
    const [user, setUser] = useState(null);
    const [loading, setLoading] = useState(true);
    const [privileges, setPrivileges] = useState([]);

    useEffect(() => {
        const token = localStorage.getItem('access_token');
        if (token) {
            fetchUser();
        } else {
            setLoading(false);
        }
    }, []);

    const fetchUser = async () => {
        try {
            const userData = await authApi.me();
            setUser(userData);
            setPrivileges(userData.privileges || []);
        } catch (error) {
            localStorage.removeItem('access_token');
            localStorage.removeItem('user');
        } finally {
            setLoading(false);
        }
    };

    const login = async (email, password) => {
        const response = await authApi.login(email, password);
        localStorage.setItem('access_token', response.access_token);
        localStorage.setItem('user', JSON.stringify(response.user));
        setUser(response.user);
        setPrivileges(response.user.privileges || []);
        return response;
    };

    const logout = () => {
        localStorage.removeItem('access_token');
        localStorage.removeItem('user');
        setUser(null);
        setPrivileges([]);
    };

    const hasPrivilege = (privilege) => {
        return privileges.includes(privilege) || privileges.includes('ELEVATED_ADMIN');
    };

    const hasAnyPrivilege = (requiredPrivileges) => {
        if (privileges.includes('ELEVATED_ADMIN')) return true;
        return requiredPrivileges.some(p => privileges.includes(p));
    };

    const isAdmin = () => hasAnyPrivilege(['ELEVATED_ADMIN', 'USER_CREATE', 'USER_EDIT', 'ROLE_EDIT']);
    const isSuperAdmin = () => privileges.includes('ELEVATED_ADMIN');

    return (
        <AuthContext.Provider value={{
            user,
            loading,
            privileges,
            login,
            logout,
            hasPrivilege,
            hasAnyPrivilege,
            isAdmin,
            isSuperAdmin,
        }}>
            {children}
        </AuthContext.Provider>
    );
};

export const useAuth = () => {
    const context = useContext(AuthContext);
    if (!context) {
        throw new Error('useAuth must be used within an AuthProvider');
    }
    return context;
};

export default AuthContext;
