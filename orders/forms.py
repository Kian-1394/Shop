from django import forms


class CartAddForm(forms.Form):
    quantity = forms.IntegerField(label="", min_value=1, max_value=10,
                                  widget=forms.NumberInput(
                                      attrs={'value': 1,
                                             'style': 'position: absolute; left: 0; top: 0; right: 0; bottom: 0;',
                                             'class': 'form-control', }))


class CouponAddForm(forms.Form):
    code = forms.CharField(max_length=10, widget=forms.TextInput(attrs={
        'style': 'position: absolute; left: 0; top: 0; right: 0; bottom: 0;',
        'class': 'form-control', }))
