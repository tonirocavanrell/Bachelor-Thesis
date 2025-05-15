import { Component, Output, EventEmitter, inject } from '@angular/core';
import { FormBuilder, FormGroup, ReactiveFormsModule } from '@angular/forms';
import { CommonModule } from '@angular/common';

// Angular Material modules
import { MatFormFieldModule }   from '@angular/material/form-field';
import { MatInputModule }       from '@angular/material/input';
import { MatSelectModule }      from '@angular/material/select';
import { MatDatepickerModule }  from '@angular/material/datepicker';
import { MatNativeDateModule }  from '@angular/material/core';
import { MatIconModule }        from '@angular/material/icon';
import { MatButtonModule }      from '@angular/material/button';

import { PipelineTag, SortField, SortOrder } from 'src/app/models/tags';
import { debounceTime, distinctUntilChanged } from 'rxjs/operators';

interface FilterFormValue {
  // General
  licences:        string[];
  libraries:       string[];
  languages:       string[];
  spokenLanguages:string[];
  regions:         string[];

  // Ranges
  createdRange:    { start: Date | null; end: Date | null };
  minDownloads:    number | null;
  maxDownloads:    number | null;
  minLikes:        number | null;
  maxLikes:        number | null;

  // Model capabilities
  pipeline_tags:   PipelineTag[];

  // Other filters
  datasets:        string[];

  // Sorting
  sort_field:      SortField;
  sort_order:      SortOrder;
}

@Component({
  selector: 'app-model-filter-bar',
  standalone: true,
  imports: [
    CommonModule,
    ReactiveFormsModule,
    MatFormFieldModule,
    MatInputModule,
    MatSelectModule,
    MatDatepickerModule,
    MatNativeDateModule,
    MatIconModule,
    MatButtonModule,
  ],
  templateUrl: './model-filter-bar.component.html',
  styleUrls: ['./filter-bar.component.scss']
})
export class ModelFilterBarComponent {
  private fb = inject(FormBuilder);

  @Output() filtersChange = new EventEmitter<FilterFormValue>();

  @Output() searchTextChange = new EventEmitter<string>();

  // Option lists
  licenceOptions       = ['MIT','Apache-2.0','GPL-3.0'];
  libraryOptions       = ['numpy','react','express'];
  languageOptions      = ['en','eu','es','fon'];
  spokenLanguageOptions= ['en','es','fr','de','zh','ar'];     // add your spoken langs here
  regionOptions        = ['us','eu','asia','other'];         // adjust as needed
  pipelineTagOptions   = Object.values(PipelineTag);
  datasetOptions       = ['imagenet','cifar10','mnist'];
  sortFieldOptions     = Object.values(SortField);
  sortOrderOptions     = Object.values(SortOrder);

  form: FormGroup = this.fb.group({
    searchText:      [''],
    // ─── General ───────────────────────────────────────
    licences:        [[]],
    libraries:       [[]],
    languages:       [[]],
    spokenLanguages: [[]],
    regions:         [[]],

    // ─── Ranges ────────────────────────────────────────
    createdRange:    this.fb.group({
      start: [null],
      end:   [null]
    }),
    minDownloads:    [null],
    maxDownloads:    [null],
    minLikes:        [null],
    maxLikes:        [null],

    // ─── Model Capabilities ────────────────────────────
    pipeline_tags:   [[]],

    // ─── Other ────────────────────────────────────────
    datasets:        [[]],

    // ─── Sorting ──────────────────────────────────────
    sort_field:      [SortField.RepositoryId],
    sort_order:      [SortOrder.Asc],
  });

  ngOnInit() {
    // whenever the search‐by‐name input changes, emit only that string
    this.form.get('searchText')!
      .valueChanges
      .pipe(debounceTime(300), distinctUntilChanged())
      .subscribe(text => {
        this.searchTextChange.emit(text);
      });
  }

  search() {
    if (!this.form.valid) {
      return;
    }

    const value = this.form.value as any;

    // Ensure dates are passed through as {start,end}
    const createdRange = {
      start: value.createdRange.start as Date | null,
      end:   value.createdRange.end   as Date | null
    };

    this.filtersChange.emit({
      licences:         value.licences,
      libraries:        value.libraries,
      languages:        value.languages,
      spokenLanguages:  value.spokenLanguages,
      regions:          value.regions,

      createdRange,
      minDownloads:     value.minDownloads,
      maxDownloads:     value.maxDownloads,
      minLikes:         value.minLikes,
      maxLikes:         value.maxLikes,

      pipeline_tags:    value.pipeline_tags,
      datasets:         value.datasets,

      sort_field:       value.sort_field,
      sort_order:       value.sort_order,
    });
  }
}
