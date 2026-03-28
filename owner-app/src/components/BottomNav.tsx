import { NavLink } from 'react-router-dom';
import { Home, ArrowLeftRight, Users, BarChart3, Settings } from 'lucide-react';

const tabs = [
  { to: '/dashboard', icon: Home, label: 'Home' },
  { to: '/transactions', icon: ArrowLeftRight, label: 'Entries' },
  { to: '/contacts', icon: Users, label: 'Contacts' },
  { to: '/reports', icon: BarChart3, label: 'Reports' },
  { to: '/settings', icon: Settings, label: 'Settings' },
] as const;

export default function BottomNav() {
  return (
    <nav className="fixed bottom-0 inset-x-0 h-14 bg-white border-t border-gray-200 z-50 md:hidden">
      <div className="flex h-full items-center justify-around">
        {tabs.map(({ to, icon: Icon, label }) => (
          <NavLink
            key={to}
            to={to}
            className={({ isActive }) =>
              `flex flex-col items-center justify-center min-w-[44px] min-h-[44px] text-xs ${
                isActive ? 'text-primary-600' : 'text-gray-500'
              }`
            }
          >
            {({ isActive }) => (
              <>
                <Icon size={22} fill={isActive ? 'currentColor' : 'none'} />
                <span className="mt-0.5">{label}</span>
              </>
            )}
          </NavLink>
        ))}
      </div>
    </nav>
  );
}
