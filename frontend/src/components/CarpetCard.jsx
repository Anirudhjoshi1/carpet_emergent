import React from 'react';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;

const CarpetCard = ({ carpet }) => {
  const imageUrl = `${BACKEND_URL}${carpet.image_url}`;
  
  return (
    <div 
      className="group relative flex flex-col gap-4 bg-transparent transition-all duration-300"
      data-testid={`carpet-card-${carpet.id}`}
    >
      {/* Image Container */}
      <div className="relative aspect-[4/5] overflow-hidden rounded-lg bg-[#F5F5F0]">
        <img
          src={imageUrl}
          alt={carpet.name}
          className="w-full h-full object-cover transition-transform duration-300 group-hover:scale-105"
          loading="lazy"
        />
        
        {/* Similarity Badge (if available) */}
        {carpet.similarity !== undefined && (
          <div className="absolute top-3 right-3 bg-white/90 backdrop-blur-sm px-3 py-1 rounded-full shadow-soft" data-testid="similarity-badge">
            <span className="text-xs font-medium text-[#1A1915]">
              {carpet.similarity}% Match
            </span>
          </div>
        )}
        
        {/* Gradient Overlay on Hover */}
        <div className="absolute inset-0 bg-gradient-to-t from-black/20 to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-300" />
      </div>
      
      {/* Carpet Info */}
      <div className="flex flex-col gap-1">
        <h3 className="font-serif text-lg font-medium text-[#1A1915] leading-tight" data-testid="carpet-name">
          {carpet.name}
        </h3>
        
        <p className="text-xs uppercase tracking-widest text-[#8F8E8A]/70" data-testid="carpet-category">
          {carpet.category}
        </p>
        
        <p className="text-xl font-serif text-[#D4A373] mt-1" data-testid="carpet-price">
          ${carpet.price.toFixed(2)}
        </p>
      </div>
    </div>
  );
};

export default CarpetCard;
