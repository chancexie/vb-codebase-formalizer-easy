' Utilities.vb - assorted helpers (mock)
Option Strict Off
Imports System
Imports System.IO

Public Class Utilities

    Public Shared Function ReadAllText(ByVal path As String) As String
        Try
            If Not File.Exists(path) Then Return ""
            Return File.ReadAllText(path)
        Catch ex As Exception
            Return ""
        End Try
    End Function

    Public Shared Function WriteAllText(ByVal path As String, ByVal content As String) As Boolean
        Try
            Dim dir As String = Path.GetDirectoryName(path)
            If Not Directory.Exists(dir) Then Directory.CreateDirectory(dir)
            File.WriteAllText(path, content)
            Return True
        Catch ex As Exception
            Return False
        End Try
    End Function

    Public Shared Sub LogLine(ByVal path As String, ByVal message As String)
        Try
            Dim line As String = DateTime.Now.ToString("yyyy-MM-dd HH:mm:ss") & " - " & message
            File.AppendAllText(path, line & Environment.NewLine)
        Catch
        End Try
    End Sub

End Class
