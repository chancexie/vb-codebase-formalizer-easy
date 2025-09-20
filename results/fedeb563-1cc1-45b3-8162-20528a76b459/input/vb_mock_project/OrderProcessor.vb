' OrderProcessor.vb - toy order processing (mock)
Option Strict Off
Imports System
Imports System.Collections.Generic

Public Class OrderProcessor

    Public Function CalculateTotal(ByVal items As List(Of Decimal), ByVal taxRate As Decimal, Optional ByVal discount As Decimal = 0D) As Decimal
        Dim sum As Decimal = 0D
        If items IsNot Nothing Then
            For Each price As Decimal In items
                sum += price
            Next
        End If
        Dim taxed As Decimal = sum * (1D + taxRate)
        If discount > 0D And discount < 1D Then
            taxed = taxed * (1D - discount)
        End If
        Return Decimal.Round(taxed, 2)
    End Function

    Public Function CanShip(ByVal order As Dictionary(Of String, Integer), ByVal stock As Dictionary(Of String, Integer)) As Boolean
        If order Is Nothing Or stock Is Nothing Then Return False
        For Each kv In order
            Dim sku As String = kv.Key
            Dim need As Integer = kv.Value
            Dim have As Integer = 0
            If stock.ContainsKey(sku) Then have = stock(sku)
            If have < need Then Return False
        Next
        Return True
    End Function

    Public Function TryAllocate(ByVal order As Dictionary(Of String, Integer), ByVal stock As Dictionary(Of String, Integer)) As Dictionary(Of String, Integer)
        If Not CanShip(order, stock) Then Return Nothing
        Dim result As New Dictionary(Of String, Integer)(stock)
        For Each kv In order
            Dim sku As String = kv.Key
            result(sku) = result(sku) - kv.Value
        Next
        Return result
    End Function

End Class
