import React, { useState, useRef } from 'react';
import { Upload, Image as ImageIcon, Check } from 'lucide-react';
import { toast } from 'sonner';
import axios from 'axios';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const AdminPanel = () => {
  const [formData, setFormData] = useState({
    name: '',
    category: 'Modern',
    price: ''
  });
  const [selectedFile, setSelectedFile] = useState(null);
  const [previewUrl, setPreviewUrl] = useState(null);
  const [uploading, setUploading] = useState(false);
  const fileInputRef = useRef(null);

  const categories = ['Modern', 'Persian', 'Oriental', 'Contemporary', 'Traditional', 'Wool', 'Silk'];

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({ ...prev, [name]: value }));
  };

  const handleFileSelect = (e) => {
    const file = e.target.files?.[0];
    if (file) {
      setSelectedFile(file);
      const url = URL.createObjectURL(file);
      setPreviewUrl(url);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (!selectedFile) {
      toast.error('Please select an image');
      return;
    }
    
    if (!formData.name || !formData.price) {
      toast.error('Please fill in all fields');
      return;
    }
    
    setUploading(true);
    
    try {
      const formDataToSend = new FormData();
      formDataToSend.append('file', selectedFile);
      formDataToSend.append('name', formData.name);
      formDataToSend.append('category', formData.category);
      formDataToSend.append('price', formData.price);
      
      const response = await axios.post(`${API}/upload`, formDataToSend, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });
      
      toast.success('Carpet uploaded and indexed successfully!');
      
      // Reset form
      setFormData({ name: '', category: 'Modern', price: '' });
      setSelectedFile(null);
      setPreviewUrl(null);
      if (fileInputRef.current) {
        fileInputRef.current.value = '';
      }
    } catch (error) {
      console.error('Upload error:', error);
      toast.error(error.response?.data?.detail || 'Failed to upload carpet');
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="min-h-screen py-16 md:py-24">
      <div className="max-w-3xl mx-auto px-6">
        {/* Header */}
        <div className="text-center mb-12">
          <h1 
            className="text-4xl md:text-5xl font-serif tracking-tight leading-tight text-[#1A1915] mb-4"
            data-testid="admin-title"
          >
            Add to Catalogue
          </h1>
          <p className="text-base md:text-lg text-[#8F8E8A] leading-relaxed">
            Upload carpet images with details to build your searchable inventory
          </p>
        </div>

        {/* Upload Form */}
        <form onSubmit={handleSubmit} className="bg-white rounded-xl shadow-medium p-8 md:p-12">
          {/* Image Upload Area */}
          <div className="mb-8">
            <label className="block text-sm font-medium tracking-wide text-[#1A1915] mb-3">
              Carpet Image *
            </label>
            
            {previewUrl ? (
              <div className="relative group">
                <img
                  src={previewUrl}
                  alt="Preview"
                  className="w-full h-80 object-cover rounded-lg"
                  data-testid="image-preview"
                />
                <button
                  type="button"
                  onClick={() => {
                    setSelectedFile(null);
                    setPreviewUrl(null);
                    if (fileInputRef.current) fileInputRef.current.value = '';
                  }}
                  className="absolute top-4 right-4 bg-white/90 hover:bg-white px-4 py-2 rounded-full text-sm font-medium shadow-soft transition-colors"
                  data-testid="remove-image-button"
                >
                  Change Image
                </button>
              </div>
            ) : (
              <div
                onClick={() => fileInputRef.current?.click()}
                data-testid="upload-area"
                className="border-2 border-dashed border-black/[0.12] hover:border-[#1A1915]/50 rounded-2xl bg-[#F5F5F0]/30 transition-colors cursor-pointer flex flex-col items-center justify-center p-12"
              >
                <ImageIcon className="text-[#8F8E8A] mb-4" size={48} />
                <p className="text-[#1A1915] font-medium mb-1">Click to upload image</p>
                <p className="text-sm text-[#8F8E8A]">PNG, JPG, WEBP up to 10MB</p>
              </div>
            )}
            
            <input
              ref={fileInputRef}
              type="file"
              accept="image/*"
              onChange={handleFileSelect}
              className="hidden"
            />
          </div>

          {/* Carpet Name */}
          <div className="mb-6">
            <label htmlFor="name" className="block text-sm font-medium tracking-wide text-[#1A1915] mb-2">
              Carpet Name *
            </label>
            <input
              id="name"
              name="name"
              type="text"
              data-testid="name-input"
              value={formData.name}
              onChange={handleInputChange}
              placeholder="e.g., Royal Persian Blue"
              className="w-full px-4 py-3 border border-black/[0.12] rounded-lg focus:outline-none focus:ring-1 focus:ring-[#1A1915]/20 transition-shadow"
              required
            />
          </div>

          {/* Category */}
          <div className="mb-6">
            <label htmlFor="category" className="block text-sm font-medium tracking-wide text-[#1A1915] mb-2">
              Category
            </label>
            <select
              id="category"
              name="category"
              data-testid="category-select"
              value={formData.category}
              onChange={handleInputChange}
              className="w-full px-4 py-3 border border-black/[0.12] rounded-lg focus:outline-none focus:ring-1 focus:ring-[#1A1915]/20 transition-shadow cursor-pointer"
            >
              {categories.map(cat => (
                <option key={cat} value={cat}>{cat}</option>
              ))}
            </select>
          </div>

          {/* Price */}
          <div className="mb-8">
            <label htmlFor="price" className="block text-sm font-medium tracking-wide text-[#1A1915] mb-2">
              Price (USD) *
            </label>
            <input
              id="price"
              name="price"
              type="number"
              data-testid="price-input"
              value={formData.price}
              onChange={handleInputChange}
              placeholder="299.99"
              step="0.01"
              min="0"
              className="w-full px-4 py-3 border border-black/[0.12] rounded-lg focus:outline-none focus:ring-1 focus:ring-[#1A1915]/20 transition-shadow"
              required
            />
          </div>

          {/* Submit Button */}
          <button
            type="submit"
            data-testid="upload-submit-button"
            disabled={uploading}
            className="w-full bg-[#1A1915] text-[#FDFCF8] hover:bg-[#1A1915]/90 h-14 px-8 rounded-full font-medium transition-transform active:scale-95 shadow-soft disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
          >
            {uploading ? (
              <>
                <div className="w-5 h-5 border-2 border-white border-t-transparent rounded-full animate-spin" />
                <span>Uploading & Indexing...</span>
              </>
            ) : (
              <>
                <Upload size={20} />
                <span>Upload & Index Carpet</span>
              </>
            )}
          </button>
        </form>
      </div>
    </div>
  );
};

export default AdminPanel;
