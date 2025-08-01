using Microsoft.Azure.Functions.Extensions.DependencyInjection;
using Microsoft.Extensions.DependencyInjection;
using LoincToCptTranslator.Services;
using LoincToCptTranslator.Data;

[assembly: FunctionsStartup(typeof(LoincToCptTranslator.Startup))]

namespace LoincToCptTranslator
{
    public class Startup : FunctionsStartup
    {
        public override void Configure(IFunctionsHostBuilder builder)
        {
            builder.Services.AddSingleton<IDataRepository, InMemoryDataRepository>();
            builder.Services.AddScoped<ITranslationService, TranslationService>();
            
            // Add logging
            builder.Services.AddLogging();
        }
    }
}