using System.ComponentModel.DataAnnotations;

namespace LoincToCptTranslator.Models
{
    public class LoincCode
    {
        [Required]
        public string Code { get; set; }
        
        public string LongName { get; set; }
        
        public string ShortName { get; set; }
        
        public string Component { get; set; }
        
        public string Property { get; set; }
        
        public string TimeAspect { get; set; }
        
        public string System { get; set; }
        
        public string ScaleType { get; set; }
        
        public string MethodType { get; set; }
        
        public string Status { get; set; }
    }
}