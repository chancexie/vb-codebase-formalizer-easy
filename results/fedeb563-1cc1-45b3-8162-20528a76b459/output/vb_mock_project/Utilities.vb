.net
' Utilities.vb - assorted helpers (mock)
Option Strict Off
Imports System
Imports System.IO

Public Class Utilities

    ''' <summary>
    ''' Reads the entire content of a file.
    ''' </summary>
    ''' <param name="path">The path to the file.</param>
    ''' <returns>The content of the file as a string, or String.Empty if the file does not exist.</returns>
    Public Shared Function ReadAllText(ByVal path As String) As String
        If Not File.Exists(path) Then Return String.Empty

        Try
            Return File.ReadAllText(path)
        Catch ex As Exception
            ' Log the error for debugging purposes
            LogLine("ErrorReadingFile.log", $"Failed to read file {path}: {ex.Message}")
            Return String.Empty
        End Try
    End Function

    ''' <summary>
    ''' Writes content to a file.
    ''' </summary>
    ''' <param name="path">The path to the file.</param>
    ''' <param name="content">The content to write to the file.</param>
    ''' <returns>True if the file was written successfully, otherwise False.</returns>
    Public Shared Function WriteAllText(ByVal path As String, ByVal content As String) As Boolean
        Try
            Dim dir As String = Path.GetDirectoryName(path)
            If Not Directory.Exists(dir) Then Directory.CreateDirectory(dir)

            File.WriteAllText(path, content)
            Return True
        Catch ex As Exception
            ' Log the error for debugging purposes
            LogLine("ErrorWritingFile.log", $"Failed to write file {path}: {ex.Message}")
            Return False
        End Try
    End Function

    ''' <summary>
    ''' Logs a line of text to a specified log file.
    ''' </summary>
    ''' <param name="logFilePath">The path to the log file.</param>
    ''' <param name="message">The message to log.</param>
    Public Shared Sub LogLine(ByVal logFilePath As String, ByVal message As String)
        Try
            Dim line As String = DateTime.Now.ToString("yyyy-MM-dd HH:mm:ss") & " - " & message
            File.AppendAllText(logFilePath, line & Environment.NewLine)
        Catch ex As Exception
            ' Log the error for debugging purposes
            LogLine("ErrorLogging.log", $"Failed to log message: {ex.Message}")
        End Try
    End Sub

End Class