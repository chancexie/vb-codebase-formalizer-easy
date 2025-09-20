.net
' ModuleCustomer.vb - legacy-style VB code (mock)
Option Strict Off
Imports System
Imports System.Text

Module ModuleCustomer

    ''' <summary>
    ''' Retrieves the full name of a customer.
    ''' </summary>
    ''' <param name="firstName">The first name of the customer.</param>
    ''' <param name="lastName">The last name of the customer.</param>
    ''' <returns>The full name of the customer, trimmed and with spaces removed.</returns>
    Public Function GetFullName(ByVal firstName As String, ByVal lastName As String) As String
        If String.IsNullOrEmpty(firstName) Then firstName = String.Empty
        If String.IsNullOrEmpty(lastName) Then lastName = String.Empty

        Return (firstName.Trim() & " " & lastName.Trim()).Trim()
    End Function

    ''' <summary>
    ''' Validates an email address.
    ''' </summary>
    ''' <param name="email">The email address to validate.</param>
    ''' <returns>True if the email is valid, otherwise false.</returns>
    Public Function IsValidEmail(ByVal email As String) As Boolean
        If String.IsNullOrEmpty(email) Then Return False

        Dim atPos As Integer = email.IndexOf("@")
        Dim dotPos As Integer = email.LastIndexOf(".")

        If atPos > 1 AndAlso dotPos > atPos + 1 AndAlso dotPos < email.Length Then
            Return True
        End If

        Return False
    End Function

    ''' <summary>
    ''' Converts customer data to a CSV string.
    ''' </summary>
    ''' <param name="id">The customer ID.</param>
    ''' <param name="firstName">The first name of the customer.</param>
    ''' <param name="lastName">The last name of the customer.</param>
    ''' <param name="email">The email address of the customer.</param>
    ''' <returns>A CSV formatted string containing the customer data.</returns>
    Public Function ToCsv(ByVal id As Integer, ByVal firstName As String, ByVal lastName As String, ByVal email As String) As String
        Using sb As New StringBuilder()
            sb.Append(id.ToString())
            sb.Append(",")
            sb.Append("""").Append(GetFullName(firstName, lastName).Replace("""", """"")).Append("""").Append(",")
            sb.Append("""").Append(If(email, String.Empty).Replace("""", """"")).Append("""")
        End Using

        Return sb.ToString()
    End Function
End Module