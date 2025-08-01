using System.ComponentModel.DataAnnotations;

namespace LoincToCptTranslator.Models
{
    public class TranslationMapping
    {
        [Required]
        public string LoincCode { get; set; }
        
        [Required]
        public string CptCode { get; set; }
        
        public string MappingType { get; set; } // Direct, Approximate, Conditional
        
        public double ConfidenceScore { get; set; } // 0.0 to 1.0
        
        public string Notes { get; set; }
        
        public string Source { get; set; }
        
        public DateTime CreatedDate { get; set; }
        
        public DateTime? LastUpdated { get; set; }
        
        public bool IsActive { get; set; } = true;
    }
}