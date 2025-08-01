using LoincToCptTranslator.Models;

namespace LoincToCptTranslator.Data
{
    public interface IDataRepository
    {
        Task<LoincCode> GetLoincCodeAsync(string code);
        Task<CptCode> GetCptCodeAsync(string code);
        Task<List<TranslationMapping>> GetMappingsAsync(string loincCode);
        Task<List<LoincCode>> GetAllLoincCodesAsync();
        Task<List<CptCode>> GetAllCptCodesAsync();
    }
}