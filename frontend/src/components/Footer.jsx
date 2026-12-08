import { Link } from 'react-router-dom';
export default function Footer() {
  return (
    <footer className="footer"><div className="container">
      <div><h4>Smart Bazar</h4><p className="small">Groceries from your neighbourhood outlets, delivered to your door. Fresh produce, daily staples and household essentials.</p></div>
      <div><h4>Shop</h4><Link to="/shop">All products</Link><Link to="/shop?offers=true">Special offers</Link><Link to="/outlets">Outlets</Link></div>
      <div><h4>Account</h4><Link to="/orders">My orders</Link><Link to="/profile">Profile</Link><Link to="/forgot-password">Forgot password</Link></div>
      <div><h4>Contact</h4><p className="small">Smart Bazar Pvt. Ltd.<br />Alkapuri, Vadodara, Gujarat 390007<br />support@smartbazar.example<br />+91 98250 00000<br />Daily 7:00 AM - 10:30 PM</p></div>
    </div><div className="container copy">&copy; {new Date().getFullYear()} Smart Bazar. All rights reserved.</div></footer>
  );
}
