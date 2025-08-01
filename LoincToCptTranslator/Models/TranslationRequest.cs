using System.ComponentModel.DataAnnotations;

namespace LoincToCptTranslator.Models
{
    public class TranslationRequest
    {
        [Required]
        public string LoincCode { get; set; }
        
        public bool IncludeDetails { get; set; } = false;
        
        public bool IncludeAlternatives { get; set; } = false;
        
        public double MinConfidenceScore { get; set; } = 0.5;
    }
}