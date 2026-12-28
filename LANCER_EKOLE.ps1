#requires -Version 7.0
[CmdletBinding()]
param(
    [ValidateSet('Preparation','Enseignant','Eleve','Simple')]
    [string]$Profil = 'Eleve',
    [switch]$Rebuild,
    [switch]$SansOuvrir,
    [switch]$VerifierSeulement,
    [switch]$Edition,
    [switch]$SansEditeur,
    [ValidateRange(1,65535)][int]$Port = 21150,
    [ValidateRange(1,65535)][int]$PortEditeur = 21151
)
$ErrorActionPreference = 'Stop'
$cli = @((Join-Path $PSScriptRoot 'outils/lancer_ecole.py'), '--profil', $Profil,
    '--port', [string]$Port, '--port-editeur', [string]$PortEditeur)
if ($Rebuild) { $cli += '--rebuild' }
if ($SansOuvrir) { $cli += '--sans-ouvrir' }
if ($VerifierSeulement) { $cli += '--verifier-seulement' }
if ($Edition) { $cli += '--edition' }
if ($SansEditeur) { $cli += '--sans-editeur' }
if (Get-Command py -CommandType Application -ErrorAction SilentlyContinue) {
    & py -3 @cli
} elseif (Get-Command python -CommandType Application -ErrorAction SilentlyContinue) {
    & python @cli
} elseif (Get-Command python3 -CommandType Application -ErrorAction SilentlyContinue) {
    & python3 @cli
} else {
    throw 'Python 3.10+ est requis.'
}
exit $LASTEXITCODE
