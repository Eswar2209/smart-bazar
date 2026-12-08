import { imgUrl } from '../api';

// Shows an SVG placeholder (with the item's name) when the image URL fails to load.
const fallback = (label = '') => 'data:image/svg+xml;utf8,' + encodeURIComponent(
  `<svg xmlns="http://www.w3.org/2000/svg" width="400" height="400"><rect width="100%" height="100%" fill="#e8f5e9"/><text x="50%" y="48%" text-anchor="middle" font-family="sans-serif" font-size="22" fill="#2e7d32" font-weight="bold">Smart Bazar</text><text x="50%" y="58%" text-anchor="middle" font-family="sans-serif" font-size="16" fill="#667085">${String(label).replace(/[<>&"]/g, '').slice(0, 28)}</text></svg>`);

export default function SafeImg({ src, alt = '', ...rest }) {
  return <img src={imgUrl(src) || fallback(alt)} alt={alt} loading="lazy" {...rest}
    onError={(e) => { if (!e.currentTarget.dataset.f) { e.currentTarget.dataset.f = 1; e.currentTarget.src = fallback(alt); } }} />;
}
