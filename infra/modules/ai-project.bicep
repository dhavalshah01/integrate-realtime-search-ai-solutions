// ============================================================================
// Foundry Project
// ============================================================================

param account_name string
param location string
param project_name string
param description string
param display_name string

#disable-next-line BCP081
resource aiServicesAccount 'Microsoft.CognitiveServices/accounts@2025-04-01-preview' existing = {
  name: account_name
  scope: resourceGroup()
}

#disable-next-line BCP081
resource project 'Microsoft.CognitiveServices/accounts/projects@2025-04-01-preview' = {
  parent: aiServicesAccount
  name: project_name
  location: location
  identity: {
    type: 'SystemAssigned'
  }
  properties: {
    description: description
    displayName: display_name
  }
}

output project_name string = project.name
output project_id string = project.id
output projectPrincipalId string = project.identity.principalId
