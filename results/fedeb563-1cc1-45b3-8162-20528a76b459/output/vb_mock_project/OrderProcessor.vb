.net
Option Strict Off
Imports System
Imports System.Collections.Generic

Public Class OrderProcessor

    ''' <summary>
    ''' Calculates the total cost of items with tax and discount.
    ''' </summary>
    ''' <param name="items">A list of item prices.</param>
    ''' <param name="taxRate">The tax rate as a decimal (e.g., 0.1 for 10%).</param>
    ''' <param name="discount">The discount rate as a decimal (e.g., 0.05 for 5%). Defaults to 0.</param>
    ''' <returns>The total cost after applying tax and discount, rounded to two decimal places.</returns>
    Public Function CalculateTotal(ByVal items As List(Of Decimal), ByVal taxRate As Decimal, Optional ByVal discount As Decimal = 0D) As Decimal
        If items Is Nothing Then Throw New ArgumentNullException("items", "Items list cannot be null.")
        Dim sum As Decimal = 0D
        For Each price As Decimal In items
            sum += price
        Next

        Dim taxed As Decimal = sum * (1D + taxRate)
        If discount > 0D AndAlso discount < 1D Then
            taxed = taxed * (1D - discount)
        End If

        Return Decimal.Round(taxed, 2)
    End Function

    ''' <summary>
    ''' Checks if an order can be shipped based on available stock.
    ''' </summary>
    ''' <param name="order">A dictionary of SKU to quantity pairs.</param>
    ''' <param name="stock">A dictionary of SKU to quantity pairs representing available stock.</param>
    ''' <returns>True if the order can be shipped, otherwise false.</returns>
    Public Function CanShip(ByVal order As Dictionary(Of String, Integer), ByVal stock As Dictionary(Of String, Integer)) As Boolean
        If order Is Nothing OrElse stock Is Nothing Then Throw New ArgumentNullException("order", "Order dictionary cannot be null.")
        For Each kv In order
            Dim sku As String = kv.Key
            Dim need As Integer = kv.Value
            Dim have As Integer = 0
            If stock.ContainsKey(sku) Then have = stock(sku)
            If have < need Then Return False
        Next

        Return True
    End Function

    ''' <summary>
    ''' Attempts to allocate items from stock based on an order.
    ''' </summary>
    ''' <param name="order">A dictionary of SKU to quantity pairs.</param>
    ''' <param name="stock">A dictionary of SKU to quantity pairs representing available stock.</param>
    ''' <returns>A new dictionary with allocated quantities, or null if the order cannot be shipped.</returns>
    Public Function TryAllocate(ByVal order As Dictionary(Of String, Integer), ByVal stock As Dictionary(Of String, Integer)) As Dictionary(Of String, Integer)
        If Not CanShip(order, stock) Then Return Nothing

        Dim result As New Dictionary(Of String, Integer)(stock)
        For Each kv In order
            Dim sku As String = kv.Key
            If result.ContainsKey(sku) Then
                result(sku) -= kv.Value
                If result(sku) < 0 Then Throw New InvalidOperationException("Insufficient stock for SKU: " & sku)
            Else
                Throw New KeyNotFoundException("SKU not found in stock dictionary.")
            End If
        Next

        Return result
    End Function

End Class