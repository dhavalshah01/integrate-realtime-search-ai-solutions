using './main.bicep'

param aiServicesName = 'aiServices'
param location = 'eastus'
param modelName = 'gpt-4.1'
param modelFormat = 'OpenAI'
param modelVersion = '2025-04-14'
param modelSkuName = 'GlobalStandard'
param modelCapacity = 30
param projectName = 'realtime-search-project'
param projectDisplayName = 'Real-Time Search Project'
param projectDescription = 'Workshop project for real-time search demos'
