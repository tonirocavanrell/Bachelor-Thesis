import { Component, Input } from '@angular/core';
import { CommonModule }  from '@angular/common';
import { MatIconModule } from '@angular/material/icon';

export interface DatasetSummary {
  fullName:    string;
  category:    string;
  lastUpdate:  Date | null;
  downloads:   number;
  likes:       number;
}

@Component({
  selector: 'app-dataset-card',
  standalone: true,
  imports: [CommonModule, MatIconModule],
  templateUrl: './dataset-card.component.html',
  styleUrls:  ['./dataset-card.component.scss']
})
export class DatasetCardComponent {
  @Input({ required: true }) dataset!: DatasetSummary;
}
