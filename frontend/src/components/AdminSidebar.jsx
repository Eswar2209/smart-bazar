import { NavLink, useNavigate } from 'react-router-dom';
import { useApp } from '../context';

export default function AdminSidebar() {
  const { logoutAdmin, admin } = useApp();
  const nav = useNavigate();
  const links = [['/admin', 'Dashboard', true], ['/admin/orders', 'Orders'], ['/admin/products', 'Products'], ['/admin/outlets', 'Outlets'], ['/admin/customers', 'Customers'], ['/admin/reports', 'Reports']];
  return (
    <aside className="sidebar">
      <span className="logo">Smart<span>Bazar</span> Admin</span>
      {links.map(([to, label, end]) => <NavLink key={to} to={to} end={end}>{label}</NavLink>)}
      <div style={{ padding: '14px 18px 4px', fontSize: '.8rem' }}>{admin?.email}</div>
      <button onClick={() => { logoutAdmin(); nav('/admin/login'); }}>Logout</button>
    </aside>
  );
}
