import { Component, Input } from '@angular/core';
import { CommonModule }  from '@angular/common';
import { MatIconModule } from '@angular/material/icon';

export interface DatasetSummary {
  datasetId:    string;
  author:    string;
  createdAt:  Date | null;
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

  openOnHuggingFace() {
    window.open(`https://huggingface.co/datasets/${this.dataset.datasetId}`, '_blank', 'noopener,noreferrer');
  }
}
