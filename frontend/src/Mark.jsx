export default function Mark({ size = 42 }) {
  return (
    <svg className="mark" width={size} height={size} viewBox="0 0 48 48" aria-hidden="true" focusable="false">
      <rect width="48" height="48" rx="16" fill="#8d74d6" />
      <path d="M9 31.5 24 15.5l15 16" fill="none" stroke="#fff" strokeWidth="2.2" strokeLinejoin="round" />
      <circle cx="18.5" cy="29" r="2.15" fill="#fff" />
      <circle cx="29.5" cy="29" r="2.15" fill="#fff" />
      <path d="M16 35c2.4 2.1 13.6 2.1 16 0" fill="none" stroke="#efe6ff" strokeWidth="1.8" strokeLinecap="round" />
    </svg>
  );
}
