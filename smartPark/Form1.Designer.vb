<Global.Microsoft.VisualBasic.CompilerServices.DesignerGenerated()> _
Partial Class Form1
    Inherits System.Windows.Forms.Form

    'Form reemplaza a Dispose para limpiar la lista de componentes.
    <System.Diagnostics.DebuggerNonUserCode()> _
    Protected Overrides Sub Dispose(ByVal disposing As Boolean)
        Try
            If disposing AndAlso components IsNot Nothing Then
                components.Dispose()
            End If
        Finally
            MyBase.Dispose(disposing)
        End Try
    End Sub

    'Requerido por el Diseñador de Windows Forms
    Private components As System.ComponentModel.IContainer

    'NOTA: el Diseñador de Windows Forms necesita el siguiente procedimiento
    'Se puede modificar usando el Diseñador de Windows Forms.  
    'No lo modifique con el editor de código.
    <System.Diagnostics.DebuggerStepThrough()> _
    Private Sub InitializeComponent()
        Me.BtnConectar1 = New System.Windows.Forms.Button()
        Me.BtnDesconectar1 = New System.Windows.Forms.Button()
        Me.BtnConectar2 = New System.Windows.Forms.Button()
        Me.BtnDesconectar2 = New System.Windows.Forms.Button()
        Me.ViCam1 = New System.Windows.Forms.PictureBox()
        Me.ViCam2 = New System.Windows.Forms.PictureBox()
        Me.Label1 = New System.Windows.Forms.Label()
        Me.Label2 = New System.Windows.Forms.Label()
        Me.CbPuerto = New System.Windows.Forms.ComboBox()
        Me.EstaCam1 = New System.Windows.Forms.TextBox()
        Me.ListAction = New System.Windows.Forms.ListBox()
        Me.EstaCam2 = New System.Windows.Forms.TextBox()
        Me.Label3 = New System.Windows.Forms.Label()
        CType(Me.ViCam1, System.ComponentModel.ISupportInitialize).BeginInit()
        CType(Me.ViCam2, System.ComponentModel.ISupportInitialize).BeginInit()
        Me.SuspendLayout()
        '
        'BtnConectar1
        '
        Me.BtnConectar1.Location = New System.Drawing.Point(94, 293)
        Me.BtnConectar1.Name = "BtnConectar1"
        Me.BtnConectar1.Size = New System.Drawing.Size(87, 23)
        Me.BtnConectar1.TabIndex = 0
        Me.BtnConectar1.Text = "Conectar"
        Me.BtnConectar1.UseVisualStyleBackColor = True
        '
        'BtnDesconectar1
        '
        Me.BtnDesconectar1.Location = New System.Drawing.Point(219, 293)
        Me.BtnDesconectar1.Name = "BtnDesconectar1"
        Me.BtnDesconectar1.Size = New System.Drawing.Size(94, 23)
        Me.BtnDesconectar1.TabIndex = 1
        Me.BtnDesconectar1.Text = "Desconectar"
        Me.BtnDesconectar1.UseVisualStyleBackColor = True
        '
        'BtnConectar2
        '
        Me.BtnConectar2.Location = New System.Drawing.Point(516, 293)
        Me.BtnConectar2.Name = "BtnConectar2"
        Me.BtnConectar2.Size = New System.Drawing.Size(75, 23)
        Me.BtnConectar2.TabIndex = 2
        Me.BtnConectar2.Text = "Conectar"
        Me.BtnConectar2.UseVisualStyleBackColor = True
        '
        'BtnDesconectar2
        '
        Me.BtnDesconectar2.Location = New System.Drawing.Point(643, 293)
        Me.BtnDesconectar2.Name = "BtnDesconectar2"
        Me.BtnDesconectar2.Size = New System.Drawing.Size(101, 23)
        Me.BtnDesconectar2.TabIndex = 3
        Me.BtnDesconectar2.Text = "Desconectar"
        Me.BtnDesconectar2.UseVisualStyleBackColor = True
        '
        'ViCam1
        '
        Me.ViCam1.Location = New System.Drawing.Point(76, 120)
        Me.ViCam1.Name = "ViCam1"
        Me.ViCam1.Size = New System.Drawing.Size(256, 159)
        Me.ViCam1.TabIndex = 4
        Me.ViCam1.TabStop = False
        '
        'ViCam2
        '
        Me.ViCam2.Location = New System.Drawing.Point(500, 120)
        Me.ViCam2.Name = "ViCam2"
        Me.ViCam2.Size = New System.Drawing.Size(244, 159)
        Me.ViCam2.TabIndex = 5
        Me.ViCam2.TabStop = False
        '
        'Label1
        '
        Me.Label1.AutoSize = True
        Me.Label1.Location = New System.Drawing.Point(73, 98)
        Me.Label1.Name = "Label1"
        Me.Label1.Size = New System.Drawing.Size(65, 16)
        Me.Label1.TabIndex = 6
        Me.Label1.Text = "Camara 1"
        '
        'Label2
        '
        Me.Label2.AutoSize = True
        Me.Label2.Location = New System.Drawing.Point(497, 98)
        Me.Label2.Name = "Label2"
        Me.Label2.Size = New System.Drawing.Size(65, 16)
        Me.Label2.TabIndex = 7
        Me.Label2.Text = "Camara 2"
        '
        'CbPuerto
        '
        Me.CbPuerto.FormattingEnabled = True
        Me.CbPuerto.Location = New System.Drawing.Point(10, 24)
        Me.CbPuerto.Name = "CbPuerto"
        Me.CbPuerto.Size = New System.Drawing.Size(171, 24)
        Me.CbPuerto.TabIndex = 8
        '
        'EstaCam1
        '
        Me.EstaCam1.Location = New System.Drawing.Point(232, 92)
        Me.EstaCam1.Name = "EstaCam1"
        Me.EstaCam1.Size = New System.Drawing.Size(100, 22)
        Me.EstaCam1.TabIndex = 9
        '
        'ListAction
        '
        Me.ListAction.FormattingEnabled = True
        Me.ListAction.ItemHeight = 16
        Me.ListAction.Location = New System.Drawing.Point(10, 370)
        Me.ListAction.Name = "ListAction"
        Me.ListAction.Size = New System.Drawing.Size(769, 68)
        Me.ListAction.TabIndex = 10
        '
        'EstaCam2
        '
        Me.EstaCam2.Location = New System.Drawing.Point(643, 92)
        Me.EstaCam2.Name = "EstaCam2"
        Me.EstaCam2.Size = New System.Drawing.Size(100, 22)
        Me.EstaCam2.TabIndex = 11
        '
        'Label3
        '
        Me.Label3.AutoSize = True
        Me.Label3.Location = New System.Drawing.Point(12, 5)
        Me.Label3.Name = "Label3"
        Me.Label3.Size = New System.Drawing.Size(120, 16)
        Me.Label3.TabIndex = 12
        Me.Label3.Text = "Seleccionar puerto"
        '
        'Form1
        '
        Me.AutoScaleDimensions = New System.Drawing.SizeF(8.0!, 16.0!)
        Me.AutoScaleMode = System.Windows.Forms.AutoScaleMode.Font
        Me.ClientSize = New System.Drawing.Size(800, 450)
        Me.Controls.Add(Me.Label3)
        Me.Controls.Add(Me.EstaCam2)
        Me.Controls.Add(Me.ListAction)
        Me.Controls.Add(Me.EstaCam1)
        Me.Controls.Add(Me.CbPuerto)
        Me.Controls.Add(Me.Label2)
        Me.Controls.Add(Me.Label1)
        Me.Controls.Add(Me.ViCam2)
        Me.Controls.Add(Me.ViCam1)
        Me.Controls.Add(Me.BtnDesconectar2)
        Me.Controls.Add(Me.BtnConectar2)
        Me.Controls.Add(Me.BtnDesconectar1)
        Me.Controls.Add(Me.BtnConectar1)
        Me.Name = "Form1"
        Me.Text = "Form1"
        CType(Me.ViCam1, System.ComponentModel.ISupportInitialize).EndInit()
        CType(Me.ViCam2, System.ComponentModel.ISupportInitialize).EndInit()
        Me.ResumeLayout(False)
        Me.PerformLayout()

    End Sub

    Friend WithEvents BtnConectar1 As Button
    Friend WithEvents BtnDesconectar1 As Button
    Friend WithEvents BtnConectar2 As Button
    Friend WithEvents BtnDesconectar2 As Button
    Friend WithEvents ViCam1 As PictureBox
    Friend WithEvents ViCam2 As PictureBox
    Friend WithEvents Label1 As Label
    Friend WithEvents Label2 As Label
    Friend WithEvents CbPuerto As ComboBox
    Friend WithEvents EstaCam1 As TextBox
    Friend WithEvents ListAction As ListBox
    Friend WithEvents EstaCam2 As TextBox
    Friend WithEvents Label3 As Label
End Class
