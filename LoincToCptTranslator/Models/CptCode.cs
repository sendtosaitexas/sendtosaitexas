using System.ComponentModel.DataAnnotations;

namespace LoincToCptTranslator.Models
{
    public class CptCode
    {
        [Required]
        public string Code { get; set; }
        
        public string Description { get; set; }
        
        public string Category { get; set; }
        
        public string Section { get; set; }
        
        public string SubSection { get; set; }
        
        public decimal? RVU { get; set; } // Relative Value Unit
        
        public string Status { get; set; }
        
        public DateTime? EffectiveDate { get; set; }
        
        public DateTime? ExpirationDate { get; set; }
    }
}