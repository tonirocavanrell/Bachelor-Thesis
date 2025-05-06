import { Component, Output, EventEmitter, inject, importProvidersFrom } from '@angular/core';
import { FormBuilder, ReactiveFormsModule } from '@angular/forms';
import { CommonModule } from '@angular/common';
import { MatDatepickerModule }  from '@angular/material/datepicker';
import { MatFormFieldModule }   from '@angular/material/form-field';
import { MatSelectModule }      from '@angular/material/select';
import { MatInputModule }       from '@angular/material/input';
import { MatSlideToggleModule } from '@angular/material/slide-toggle';
import { Ng5SliderModule } from 'ng5-slider';

@Component({
  selector: 'app-filter-bar',
  standalone: true,
  imports: [
    CommonModule, ReactiveFormsModule,
    MatDatepickerModule, MatFormFieldModule,
    MatSelectModule, MatInputModule, MatSlideToggleModule
],
  providers: [
    Ng5SliderModule
  ],
  templateUrl: './filter-bar.component.html',
  styleUrls:  ['./filter-bar.component.scss']
})
export class FilterBarComponent {
  private fb = inject(FormBuilder);

  @Output() filtersChange = new EventEmitter<any>();

  form = this.fb.group({
    created: this.fb.group({
      start: null,
      end:   null,
    }),
    // slider: two separate controls so ng5‑slider can bind to each
    commitMin: 0,
    commitMax: 1000,
  
    license:     '',
    language:    '',
    lightweight: false,
    sort:        this.fb.group({ field: 'likes', dir: 'desc' })
  });
  

  /** Emit on explicit click (better UX for heavy queries).
      Drop if you prefer auto‑update via valueChanges. */
  search() {
    this.filtersChange.emit(this.form.value);
  }
}