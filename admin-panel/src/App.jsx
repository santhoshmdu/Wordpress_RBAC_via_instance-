import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext';
import ProtectedRoute from './components/ProtectedRoute';
import Layout from './components/Layout/Layout';
import Login from './pages/Login';
import Dashboard from './pages/Dashboard';
import UsersPage from './pages/Users/UsersPage';
import RolesPage from './pages/Roles/RolesPage';
import InstancesPage from './pages/Instances/InstancesPage';
import DeltasPage from './pages/Deltas/DeltasPage';
import SnapshotsPage from './pages/Snapshots/SnapshotsPage';
import PromotionsPage from './pages/Promotions/PromotionsPage';
import SecurityPage from './pages/Security/SecurityPage';
import AuditPage from './pages/Audit/AuditPage';
import './index.css';

function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/login" element={<Login />} />

          <Route path="/" element={
            <ProtectedRoute>
              <Layout>
                <Navigate to="/dashboard" replace />
              </Layout>
            </ProtectedRoute>
          } />

          <Route path="/dashboard" element={
            <ProtectedRoute>
              <Layout><Dashboard /></Layout>
            </ProtectedRoute>
          } />

          <Route path="/users" element={
            <ProtectedRoute requiredPrivileges={['USER_READ', 'ELEVATED_ADMIN']}>
              <Layout><UsersPage /></Layout>
            </ProtectedRoute>
          } />

          <Route path="/roles" element={
            <ProtectedRoute requiredPrivileges={['ROLE_READ', 'ELEVATED_ADMIN']}>
              <Layout><RolesPage /></Layout>
            </ProtectedRoute>
          } />

          <Route path="/instances" element={
            <ProtectedRoute>
              <Layout><InstancesPage /></Layout>
            </ProtectedRoute>
          } />

          <Route path="/deltas" element={
            <ProtectedRoute>
              <Layout><DeltasPage /></Layout>
            </ProtectedRoute>
          } />

          <Route path="/snapshots" element={
            <ProtectedRoute requiredPrivileges={['CONTENT_APPROVE', 'ELEVATED_ADMIN']}>
              <Layout><SnapshotsPage /></Layout>
            </ProtectedRoute>
          } />

          <Route path="/promotions" element={
            <ProtectedRoute requiredPrivileges={['CONTENT_APPROVE', 'ELEVATED_ADMIN']}>
              <Layout><PromotionsPage /></Layout>
            </ProtectedRoute>
          } />

          <Route path="/security" element={
            <ProtectedRoute requiredPrivileges={['ELEVATED_ADMIN']}>
              <Layout><SecurityPage /></Layout>
            </ProtectedRoute>
          } />

          <Route path="/audit" element={
            <ProtectedRoute requiredPrivileges={['ELEVATED_ADMIN']}>
              <Layout><AuditPage /></Layout>
            </ProtectedRoute>
          } />

          <Route path="*" element={<Navigate to="/dashboard" replace />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
}

export default App;
