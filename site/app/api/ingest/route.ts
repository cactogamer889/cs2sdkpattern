import { handleIngest, handleOptions, methodNotAllowed } from '../../../lib/api.mjs';

export const runtime = 'nodejs';
export const dynamic = 'force-dynamic';
export const maxDuration = 30;

export async function POST(request: Request) {
  return handleIngest(request);
}

export async function GET(request: Request) {
  return methodNotAllowed(request, ['POST', 'OPTIONS'], { cors: false });
}

export async function PUT(request: Request) {
  return methodNotAllowed(request, ['POST', 'OPTIONS'], { cors: false });
}

export async function PATCH(request: Request) {
  return methodNotAllowed(request, ['POST', 'OPTIONS'], { cors: false });
}

export async function DELETE(request: Request) {
  return methodNotAllowed(request, ['POST', 'OPTIONS'], { cors: false });
}

export async function OPTIONS(request: Request) {
  return handleOptions(request, { methods: ['POST', 'OPTIONS'], cors: false });
}
