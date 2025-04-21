import { mergeApplicationConfig, ApplicationConfig, importProvidersFrom } from '@angular/core';
import { provideServerRendering } from '@angular/platform-server';
import { FlexLayoutServerModule } from '@ngbracket/ngx-layout/server';
import { provideNativeDateAdapter } from '@angular/material/core';
import { appConfig } from './app.config';

const serverConfig: ApplicationConfig = {
  providers: [
    provideServerRendering(),
    provideNativeDateAdapter(),        // date‑picker adapter
    importProvidersFrom(FlexLayoutServerModule)
  ]
};

export const config = mergeApplicationConfig(appConfig, serverConfig);
