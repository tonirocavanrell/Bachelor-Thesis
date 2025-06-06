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

  get repoName(): string {
    const parts = this.dataset.datasetId.split('/');
    return parts.length > 1 ? parts.slice(1).join('/') : ''; 
  }

  get authorUrl(): string {
    return `https://huggingface.co/${this.dataset.author}`;
  }

  get repoUrl(): string {
    return `https://huggingface.co/${this.dataset.datasetId}`;
  }

  openOnHuggingFace() {
    window.open(`https://huggingface.co/datasets/${this.dataset.datasetId}`, '_blank', 'noopener,noreferrer');
  }

  openAuthorPage(): void {
    window.open(this.authorUrl, '_blank', 'noopener,noreferrer');
  }
}
