Set WshShell = CreateObject("WScript.Shell") 
' O zero (0) ali no final é o comando para ESCONDER a janela
WshShell.Run chr(34) & "IniciarSistema.bat" & chr(34), 0
Set WshShell = Nothing