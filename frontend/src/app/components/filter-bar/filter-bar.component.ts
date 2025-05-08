import { Component, Output, EventEmitter, inject, importProvidersFrom } from '@angular/core';
import { FormBuilder, ReactiveFormsModule } from '@angular/forms';
import { CommonModule } from '@angular/common';
import { MatDatepickerModule }  from '@angular/material/datepicker';
import { MatFormFieldModule }   from '@angular/material/form-field';
import { MatSelectModule }      from '@angular/material/select';
import { MatInputModule }       from '@angular/material/input';
import { MatSlideToggleModule } from '@angular/material/slide-toggle';
import { Ng5SliderModule } from 'ng5-slider';
import { OtherTag, PipelineTag, SortField, SortOrder } from 'src/app/models/tags';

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

  regionOptions      = ['us', 'eu'];
  licenceOptions     = ['MIT', 'Apache-2.0', 'GPL-3.0'];
  languageOptions    = ['en', 'eu', 'es', 'fon'];
  libraryOptions     = ['numpy', 'react', 'express'];
  pipelineTagOptions = Object.values(PipelineTag);
  otherTagOptions    = Object.values(OtherTag);
  sortFieldOptions   = Object.values(SortField);
  sortOrderOptions   = Object.values(SortOrder);
  datasetOptions     = ['imagenet', 'cifar10', 'mnist'];

  form = this.fb.group({
    regions:       [[]],
     licences:      [[]],
     languages:     [[]],
     libraries:     [[]],
     pipeline_tags: [[]],
     other_tags:    [[]],
     datasets:      [[]],

    sort_field: SortField.RepositoryId,
    sort_order:   SortOrder.Asc
  });
  

  search() {
    this.filtersChange.emit(this.form.value);
  }
}