import { Link } from 'react-router-dom';
import SafeImg from './SafeImg';
export default function CategoryCard({ c }) {
  return <Link to={`/shop?category=${c.slug}`} className="card cat"><SafeImg src={c.image} alt={c.name} /><b>{c.name}</b></Link>;
}
