namespace LoincToCptTranslator.Models
{
    public class TranslationResponse
    {
        public string LoincCode { get; set; }
        
        public LoincCode LoincDetails { get; set; }
        
        public List<TranslationResult> Results { get; set; } = new List<TranslationResult>();
        
        public bool Success { get; set; }
        
        public string ErrorMessage { get; set; }
        
        public DateTime ProcessedAt { get; set; } = DateTime.UtcNow;
    }
    
    public class TranslationResult
    {
        public string CptCode { get; set; }
        
        public CptCode CptDetails { get; set; }
        
        public string MappingType { get; set; }
        
        public double ConfidenceScore { get; set; }
        
        public string Notes { get; set; }
    }
}