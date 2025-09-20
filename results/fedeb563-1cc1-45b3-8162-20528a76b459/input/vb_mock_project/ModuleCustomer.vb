' ModuleCustomer.vb - legacy-style VB code (mock)
Option Strict Off
Imports System
Imports System.Text

Module ModuleCustomer

    Public Function GetFullName(ByVal firstName As String, ByVal lastName As String) As String
        If firstName Is Nothing Then firstName = ""
        If lastName Is Nothing Then lastName = ""
        Return (firstName.Trim() & " " & lastName.Trim()).Trim()
    End Function

    Public Function IsValidEmail(ByVal email As String) As Boolean
        If email Is Nothing Then Return False
        Dim atPos As Integer = InStr(email, "@")
        Dim dotPos As Integer = InStrRev(email, ".")
        If atPos > 1 And dotPos > atPos + 1 And dotPos < Len(email) Then
            Return True
        End If
        Return False
    End Function

    Public Function ToCsv(ByVal id As Integer, ByVal firstName As String, ByVal lastName As String, ByVal email As String) As String
        Dim sb As New StringBuilder()
        sb.Append(id.ToString())
        sb.Append(",")
        sb.Append("""").Append(GetFullName(firstName, lastName).Replace("""", """"")).Append("""").Append(",")
        sb.Append("""").Append(If(email, String.Empty).Replace("""", """"")).Append("""")
        Return sb.ToString()
    End Function

End Module
