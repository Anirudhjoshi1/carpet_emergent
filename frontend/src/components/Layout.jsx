import React from 'react';
import { Link, useLocation } from 'react-router-dom';

const Layout = ({ children }) => {
  const location = useLocation();
  
  const isActive = (path) => location.pathname === path;
  
  return (
    <div className="min-h-screen flex flex-col">
      {/* Navigation */}
      <nav className="bg-[#1A1915] text-[#FDFCF8] sticky top-0 z-50" data-testid="main-nav">
        <div className="max-w-7xl mx-auto px-6 md:px-12">
          <div className="flex items-center justify-between h-16">
            {/* Logo */}
            <Link to="/" className="flex items-center gap-3" data-testid="logo-link">
              <div className="w-8 h-8 bg-[#D4A373] rounded-md flex items-center justify-center">
                <span className="text-[#1A1915] font-bold text-lg">C</span>
              </div>
              <span className="font-serif text-xl tracking-tight">Carpet Finder</span>
            </Link>
            
            {/* Navigation Links */}
            <div className="flex items-center gap-1">
              <Link
                to="/"
                data-testid="search-nav-link"
                className={`px-4 py-2 rounded-full transition-colors ${
                  isActive('/') 
                    ? 'bg-[#D4A373] text-[#1A1915] font-medium' 
                    : 'text-[#FDFCF8]/70 hover:text-[#FDFCF8] hover:bg-[#FDFCF8]/10'
                }`}
              >
                Search
              </Link>
              <Link
                to="/admin"
                data-testid="admin-nav-link"
                className={`px-4 py-2 rounded-full transition-colors ${
                  isActive('/admin') 
                    ? 'bg-[#D4A373] text-[#1A1915] font-medium' 
                    : 'text-[#FDFCF8]/70 hover:text-[#FDFCF8] hover:bg-[#FDFCF8]/10'
                }`}
              >
                Admin
              </Link>
            </div>
          </div>
        </div>
      </nav>
      
      {/* Main Content */}
      <main className="flex-1">
        {children}
      </main>
      
      {/* Footer */}
      <footer className="bg-[#F5F5F0] border-t border-black/[0.06] py-8 mt-24">
        <div className="max-w-7xl mx-auto px-6 md:px-12 text-center">
          <p className="text-sm text-[#8F8E8A]">
            Powered by AI · CLIP + LanceDB · Built with React & FastAPI
          </p>
        </div>
      </footer>
    </div>
  );
};

export default Layout;
