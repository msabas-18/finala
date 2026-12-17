# Ejecutar desde PowerShell en la raíz del proyecto: .\iniciar.ps1
if (-not $env:MUSCUGUIA_ADMIN_PASSWORD) {
  $segura = Read-Host "Contraseña del gestor (mínimo 8 caracteres)" -AsSecureString
  $env:MUSCUGUIA_ADMIN_PASSWORD = [System.Net.NetworkCredential]::new("", $segura).Password
}
python -m backend.server
