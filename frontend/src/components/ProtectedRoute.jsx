import { Navigate, useLocation } from 'react-router-dom';
import { useApp } from '../context';

// admin=true  -> only a logged-in administrator; otherwise -> only a logged-in customer.
// (The backend enforces the same rules on every API call; this just gives a clean UX.)
export default function ProtectedRoute({ admin = false, children }) {
  const { user, admin: adminUser, ready } = useApp();
  const loc = useLocation();
  if (!ready) return <div className="empty">Loading...</div>;
  if (admin) return adminUser ? children : <Navigate to="/admin/login" replace />;
  return user ? children : <Navigate to="/login" state={{ from: loc.pathname }} replace />;
}
