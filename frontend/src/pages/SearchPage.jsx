import React, { useState, useRef } from 'react';
import { Search, Camera, Upload } from 'lucide-react';
import { toast } from 'sonner';
import axios from 'axios';
import CarpetCard from '../components/CarpetCard';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const SearchPage = () => {
  const [searchQuery, setSearchQuery] = useState('');
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [searchType, setSearchType] = useState('text'); // 'text' or 'image'
  const fileInputRef = useRef(null);

  const handleTextSearch = async (e) => {
    e.preventDefault();
    if (!searchQuery.trim()) return;
    
    setLoading(true);
    setSearchType('text');
    
    try {
      const formData = new FormData();
      formData.append('text_query', searchQuery);
      
      const response = await axios.post(`${API}/search`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });
      
      setResults(response.data);
      
      if (response.data.length === 0) {
        toast.info('No carpets found matching your search');
      }
    } catch (error) {
      console.error('Search error:', error);
      toast.error('Failed to search carpets');
    } finally {
      setLoading(false);
    }
  };

  const handleImageSearch = async (file) => {
    if (!file) return;
    
    setLoading(true);
    setSearchType('image');
    
    try {
      const formData = new FormData();
      formData.append('image_query', file);
      
      const response = await axios.post(`${API}/search`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });
      
      setResults(response.data);
      toast.success(`Found ${response.data.length} similar carpets`);
    } catch (error) {
      console.error('Image search error:', error);
      toast.error('Failed to search by image');
    } finally {
      setLoading(false);
    }
  };

  const handleFileSelect = (e) => {
    const file = e.target.files?.[0];
    if (file) {
      handleImageSearch(file);
    }
  };

  return (
    <div className="min-h-screen">
      {/* Hero Section */}
      <div className="bg-[#FDFCF8] py-16 md:py-24">
        <div className="max-w-7xl mx-auto px-6 md:px-12">
          {/* Title */}
          <div className="text-center mb-12">
            <h1 
              className="text-5xl md:text-6xl font-serif tracking-tight leading-[1.1] text-[#1A1915] mb-4"
              data-testid="page-title"
            >
              Find Your Perfect Carpet
            </h1>
            <p className="text-base md:text-lg text-[#8F8E8A] leading-relaxed max-w-2xl mx-auto">
              Search by description or upload a photo to discover carpets that match your style
            </p>
          </div>

          {/* Search Bar */}
          <div className="max-w-3xl mx-auto">
            <div className="bg-white shadow-soft rounded-full p-2 flex items-center gap-2">
              <form onSubmit={handleTextSearch} className="flex-1 flex items-center gap-2">
                <Search className="ml-4 text-[#8F8E8A]" size={20} />
                <input
                  type="text"
                  data-testid="search-input"
                  placeholder="Describe your ideal carpet (e.g., 'blue floral Persian rug')..."
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  className="flex-1 bg-transparent border-none outline-none text-lg placeholder:text-[#8F8E8A]/50 px-2"
                />
                <button
                  type="submit"
                  data-testid="search-button"
                  disabled={loading}
                  className="bg-[#1A1915] text-[#FDFCF8] hover:bg-[#1A1915]/90 h-12 px-8 rounded-full font-medium transition-transform active:scale-95 shadow-soft disabled:opacity-50"
                >
                  Search
                </button>
              </form>
              
              <div className="h-8 w-px bg-black/[0.06]" />
              
              <button
                onClick={() => fileInputRef.current?.click()}
                data-testid="visual-search-button"
                disabled={loading}
                className="flex items-center gap-2 px-6 py-3 hover:bg-[#F5F5F0] rounded-full transition-colors text-[#1A1915] disabled:opacity-50"
              >
                <Camera size={20} />
                <span className="text-sm font-medium hidden md:inline">Visual Search</span>
              </button>
              
              <input
                ref={fileInputRef}
                type="file"
                accept="image/*"
                onChange={handleFileSelect}
                className="hidden"
              />
            </div>
            
            <p className="text-center text-xs text-[#8F8E8A] mt-4 uppercase tracking-widest">
              AI-Powered Semantic Search
            </p>
          </div>
        </div>
      </div>

      {/* Results Section */}
      <div className="max-w-7xl mx-auto px-6 md:px-12 py-12">
        {loading ? (
          <div className="text-center py-20">
            <div className="inline-flex flex-col items-center gap-4">
              <div className="w-12 h-12 border-4 border-[#D4A373] border-t-transparent rounded-full animate-spin" />
              <p className="text-[#8F8E8A] text-sm uppercase tracking-widest">Analyzing patterns...</p>
            </div>
          </div>
        ) : results.length > 0 ? (
          <div>
            <div className="mb-8">
              <h2 className="text-2xl font-serif font-medium text-[#1A1915] mb-2">
                Search Results
              </h2>
              <p className="text-sm text-[#8F8E8A]">
                Found {results.length} {results.length === 1 ? 'carpet' : 'carpets'} matching your {searchType === 'text' ? 'description' : 'image'}
              </p>
            </div>
            
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-x-8 gap-y-12">
              {results.map((carpet) => (
                <CarpetCard key={carpet.id} carpet={carpet} />
              ))}
            </div>
          </div>
        ) : (
          <div className="text-center py-20" data-testid="empty-state">
            <Upload className="mx-auto text-[#8F8E8A]/30 mb-4" size={64} />
            <h3 className="text-2xl font-serif text-[#1A1915] mb-2">
              Start Your Search
            </h3>
            <p className="text-[#8F8E8A] max-w-md mx-auto">
              Use the search bar above to describe what you're looking for, or upload an image for visual search
            </p>
          </div>
        )}
      </div>
    </div>
  );
};

export default SearchPage;
