$scriptPath = [IO.Path]::ChangeExtension($PSCommandPath, 'py')
if (Get-Command py -ErrorAction SilentlyContinue) {
    & py -3 -X utf8 $scriptPath @args
} else {
    & python -X utf8 $scriptPath @args
}
exit $LASTEXITCODE
