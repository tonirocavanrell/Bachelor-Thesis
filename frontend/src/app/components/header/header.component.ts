import { CommonModule } from '@angular/common';
import { Component, EventEmitter, Output } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Router, RouterModule } from '@angular/router';

interface NavLink {
  label: string;
  path: string;
}

@Component({
  selector: 'app-header',
  imports: [
    CommonModule,
    FormsModule,
    RouterModule
  ],
  templateUrl: './header.component.html',
  styleUrls: ['./header.component.scss']
})
export class HeaderComponent {
  @Output() searchEvent = new EventEmitter<string>();
  searchTerm = '';

  navLinks: NavLink[] = [
    { label: 'Models',       path: '/models' },
    { label: 'Training Dataset', path: '/datasets' },
  ];

  constructor(private router: Router) {}

  onSearch() {
    const q = this.searchTerm.trim();
    if (!q) return;
    // emit or navigate
    this.searchEvent.emit(q);
    this.router.navigate(['/models'], { queryParams: { q } });
  }

  goHome() {
    this.router.navigate(['/']);
  }
}
