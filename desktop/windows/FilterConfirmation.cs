using System.Windows;
using System.Windows.Controls;
using System.Windows.Data;
using System.Windows.Media;

namespace EwP.Desktop;

// The OS owns UAC. This is only EwP's preceding, ordinary-user confirmation window.
sealed class FilterConfirmation : Window
{
    FilterConfirmation(Window owner, Appearance appearance, string text, bool pl)
    {
        Owner = owner; Title = "EwP Transcripts"; Icon = owner.Icon; FontFamily = owner.FontFamily;
        Background = owner.Background; Foreground = owner.Foreground;
        ShowInTaskbar = false; ResizeMode = ResizeMode.NoResize;
        WindowStartupLocation = WindowStartupLocation.CenterOwner;
        Width = Math.Min(600, Math.Max(280, Math.Min(owner.ActualWidth - 40, SystemParameters.WorkArea.Width - 40)));
        MaxHeight = Math.Max(240, SystemParameters.WorkArea.Height - 40);
        SizeToContent = SizeToContent.Height;
        var panel = new StackPanel();
        panel.Children.Add(new TextBlock { Text = pl ? "Filtr prywatności" : "Privacy filter", FontSize = 21,
            FontWeight = FontWeights.SemiBold, Margin = new Thickness(0, 0, 0, 14), TextWrapping = TextWrapping.Wrap });
        panel.Children.Add(new TextBlock { Text = text, FontSize = 14, TextWrapping = TextWrapping.Wrap });
        var actions = new WrapPanel { Margin = new Thickness(0, 22, 0, 0), HorizontalAlignment = HorizontalAlignment.Right };
        foreach (bool accept in new[] { false, true })
        {
            var button = new Button { Content = accept ? (pl ? "Kontynuuj" : "Continue") : (pl ? "Anuluj" : "Cancel"),
                IsCancel = !accept, IsDefault = !accept, MinWidth = 100, Padding = new Thickness(16, 8, 16, 8),
                Margin = new Thickness(8, 0, 0, 8), Style = ButtonStyle(appearance.Theme == "dark"), Foreground = Foreground };
            button.Click += (_, _) => DialogResult = accept;
            actions.Children.Add(button);
        }
        panel.Children.Add(actions);
        Content = new Border { Background = Background, Padding = new Thickness(24),
            Child = new ScrollViewer { VerticalScrollBarVisibility = ScrollBarVisibility.Auto,
                HorizontalScrollBarVisibility = ScrollBarVisibility.Disabled, Content = panel } };
        SourceInitialized += (_, _) => TitleBar.Apply(this, appearance);
    }
    static Style ButtonStyle(bool dark)
    {
        Brush Color(string value) => (Brush)new BrushConverter().ConvertFromInvariantString(value)!;
        var border = new FrameworkElementFactory(typeof(Border));
        border.SetBinding(Border.BackgroundProperty, new Binding("Background") { RelativeSource = RelativeSource.TemplatedParent });
        border.SetBinding(Border.BorderBrushProperty, new Binding("BorderBrush") { RelativeSource = RelativeSource.TemplatedParent });
        border.SetBinding(Border.BorderThicknessProperty, new Binding("BorderThickness") { RelativeSource = RelativeSource.TemplatedParent });
        border.SetBinding(Border.PaddingProperty, new Binding("Padding") { RelativeSource = RelativeSource.TemplatedParent });
        border.SetValue(Border.CornerRadiusProperty, new CornerRadius(4));
        var content = new FrameworkElementFactory(typeof(ContentPresenter));
        content.SetValue(ContentPresenter.HorizontalAlignmentProperty, HorizontalAlignment.Center);
        content.SetValue(ContentPresenter.VerticalAlignmentProperty, VerticalAlignment.Center);
        content.SetValue(ContentPresenter.RecognizesAccessKeyProperty, true);
        border.AppendChild(content);
        var style = new Style(typeof(Button));
        style.Setters.Add(new Setter(Control.TemplateProperty, new ControlTemplate(typeof(Button)) { VisualTree = border }));
        style.Setters.Add(new Setter(Control.BackgroundProperty, Color(dark ? "#24485c" : "#dce8f0")));
        style.Setters.Add(new Setter(Control.BorderBrushProperty, Color(dark ? "#5896b2" : "#7994a5")));
        style.Setters.Add(new Setter(Control.BorderThicknessProperty, new Thickness(1)));
        var hover = new Trigger { Property = IsMouseOverProperty, Value = true };
        hover.Setters.Add(new Setter(Control.BackgroundProperty, Color(dark ? "#34657f" : "#c9dfe9")));
        style.Triggers.Add(hover);
        var focus = new Trigger { Property = IsKeyboardFocusedProperty, Value = true };
        focus.Setters.Add(new Setter(Control.BorderBrushProperty, Color(dark ? "#b3d5e4" : "#24485c")));
        style.Triggers.Add(focus);
        return style;
    }
    internal static bool Confirm(Window owner, Appearance appearance, string text, bool pl) =>
        new FilterConfirmation(owner, appearance, text, pl).ShowDialog() == true;
}
