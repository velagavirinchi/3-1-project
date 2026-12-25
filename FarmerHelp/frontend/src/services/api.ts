import {
  ChatMessage,
  CropSummary,
  FarmProfile,
  LanguageCode,
  LocationData,
  RecommendationResponse,
  SoilAnalysisData,
  WeatherData
} from '../types';

export const isCapacitorNative = (): boolean => {
  return typeof (window as any).Capacitor !== 'undefined' && 
         typeof (window as any).Capacitor.isNativePlatform === 'function' &&
         (window as any).Capacitor.isNativePlatform();
};

export const getBaseUrl = (): string => {
  const saved = localStorage.getItem('krishi_server_url');
  if (saved && saved.trim()) {
    return saved.trim().replace(/\/+$/, '');
  }
  if (isCapacitorNative() || window.location.origin === 'http://localhost' || window.location.origin === 'capacitor://localhost') {
    return 'http://10.186.136.151:8000/api';
  }
  return import.meta.env.VITE_API_URL || '/api';
};

export const getUserId = (): string => {
  let uid = localStorage.getItem('krishi_user_id');
  if (!uid) {
    uid = 'user_' + Math.random().toString(36).substring(2, 10) + '_' + Date.now();
    localStorage.setItem('krishi_user_id', uid);
  }
  return uid;
};

const getHeaders = (extra: Record<string, string> = {}): Record<string, string> => ({
  'Content-Type': 'application/json',
  'X-User-ID': getUserId(),
  ...extra
});

export const api = {
  // Chat standard endpoint
  async sendChatMessage(
    message: string,
    language: LanguageCode = 'en',
    location?: LocationData,
    soilType?: string,
    sessionId: string = 'default_session',
    farmProfile?: FarmProfile,
    detailLevel: string = 'simple',
    imageData?: string
  ) {
    const res = await fetch(`${getBaseUrl()}/chat`, {
      method: 'POST',
      headers: getHeaders(),
      body: JSON.stringify({
        message,
        user_id: getUserId(),
        language,
        session_id: sessionId,
        location,
        soil_type: soilType,
        farm_profile: farmProfile,
        detail_level: detailLevel,
        image_data: imageData
      })
    });
    if (!res.ok) throw new Error('Chat API failed');
    return res.json();
  },

  // SSE streaming chat
  async streamChatMessage(
    message: string,
    language: LanguageCode = 'en',
    location?: LocationData,
    soilType?: string,
    sessionId: string = 'default_session',
    farmProfile?: FarmProfile,
    detailLevel: string = 'simple',
    onToken?: (token: string) => void,
    onMetadata?: (meta: any) => void,
    onDone?: () => void,
    onError?: (err: any) => void,
    signal?: AbortSignal,
    imageData?: string
  ) {
    try {
      const response = await fetch(`${getBaseUrl()}/chat/stream`, {
        method: 'POST',
        headers: getHeaders(),
        signal,
        body: JSON.stringify({
          message,
          user_id: getUserId(),
          language,
          session_id: sessionId,
          location,
          soil_type: soilType,
          farm_profile: farmProfile,
          detail_level: detailLevel,
          image_data: imageData
        })
      });

      if (!response.ok || !response.body) {
        throw new Error('Streaming connection failed');
      }

      const reader = response.body.getReader();
      const decoder = new TextDecoder();
      let buffer = '';

      while (true) {
        const { value, done } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split('\n\n');
        buffer = lines.pop() || '';

        for (const line of lines) {
          if (line.startsWith('data: ')) {
            const dataStr = line.replace('data: ', '').trim();
            if (!dataStr) continue;
            try {
              const parsed = JSON.parse(dataStr);
              if (parsed.type === 'token' && onToken) {
                onToken(parsed.token);
              } else if (parsed.type === 'metadata' && onMetadata) {
                onMetadata(parsed);
              } else if (parsed.type === 'done' && onDone) {
                onDone();
              }
            } catch (e) {
              console.error('SSE parse error:', e);
            }
          }
        }
      }
      if (onDone) onDone();
    } catch (err) {
      if (onError) onError(err);
    }
  },

  // Crop Recommendation
  async getCropRecommendation(params: Record<string, any>): Promise<RecommendationResponse> {
    const res = await fetch(`${getBaseUrl()}/recommend`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(params)
    });
    if (!res.ok) throw new Error('Recommendation API failed');
    return res.json();
  },

  // Soil Analysis
  async analyzeSoil(params: Record<string, any>): Promise<SoilAnalysisData> {
    const res = await fetch(`${getBaseUrl()}/soil/analyze`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(params)
    });
    if (!res.ok) throw new Error('Soil Analysis API failed');
    return res.json();
  },

  // Weather
  async getWeather(params: { state?: string; district?: string; lat?: number; lon?: number }): Promise<WeatherData> {
    const query = new URLSearchParams();
    if (params.state) query.append('state', params.state);
    if (params.district) query.append('district', params.district);
    if (params.lat) query.append('lat', params.lat.toString());
    if (params.lon) query.append('lon', params.lon.toString());

    const res = await fetch(`${getBaseUrl()}/weather?${query.toString()}`);
    if (!res.ok) throw new Error('Weather API failed');
    return res.json();
  },

  // Crops Encyclopedia
  async getCrops(search?: string, season?: string, state?: string): Promise<{ crops: CropSummary[]; total_count: number }> {
    const query = new URLSearchParams();
    if (search) query.append('search', search);
    if (season) query.append('season', season);
    if (state) query.append('state', state);

    const res = await fetch(`${getBaseUrl()}/crops?${query.toString()}`);
    if (!res.ok) throw new Error('Crops listing API failed');
    return res.json();
  },

  async getCropDetail(cropName: string) {
    const res = await fetch(`${getBaseUrl()}/crops/${encodeURIComponent(cropName)}`);
    if (!res.ok) throw new Error('Crop detail API failed');
    return res.json();
  },

  // Geography
  async getStates(): Promise<string[]> {
    const res = await fetch(`${getBaseUrl()}/geography/states`);
    if (!res.ok) return [];
    const data = await res.json();
    return data.states || [];
  },

  async getDistricts(state?: string): Promise<{ State_Name: string; District_Name: string; latitude: number; longitude: number }[]> {
    const query = state ? `?state=${encodeURIComponent(state)}` : '';
    const res = await fetch(`${getBaseUrl()}/geography/districts${query}`);
    if (!res.ok) return [];
    const data = await res.json();
    return data.districts || [];
  },

  // Farm Profile
  async getFarmProfile(userId: string = 'guest'): Promise<FarmProfile> {
    const res = await fetch(`${getBaseUrl()}/farm?user_id=${userId}`);
    if (!res.ok) throw new Error('Get farm profile failed');
    const data = await res.json();
    return data.profile;
  },

  async saveFarmProfile(profile: FarmProfile, userId: string = 'guest') {
    const res = await fetch(`${getBaseUrl()}/farm?user_id=${userId}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(profile)
    });
    if (!res.ok) throw new Error('Save farm profile failed');
    return res.json();
  },

  // Admin & Health
  async getAdminStatus() {
    const res = await fetch(`${getBaseUrl()}/admin/status`);
    if (!res.ok) throw new Error('Admin status API failed');
    return res.json();
  },

  async getHealth() {
    const res = await fetch(`${getBaseUrl()}/health`);
    if (!res.ok) return { status: 'offline' };
    return res.json();
  },

  // History
  async getChatHistory(sessionId: string) {
    const res = await fetch(`${getBaseUrl()}/chat/history/${sessionId}`);
    if (!res.ok) return { messages: [] };
    return res.json();
  },

  async clearChatHistory(sessionId: string) {
    const res = await fetch(`${getBaseUrl()}/chat/history/${sessionId}`, { method: 'DELETE' });
    return res.json();
  },

  async resetFarmContext(sessionId: string, userId: string = 'default_user') {
    const res = await fetch(`${getBaseUrl()}/chat/reset-context`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ session_id: sessionId, user_id: userId })
    });
    return res.json();
  },

  // Market & Profit Intelligence
  async getMarketPrices(crop: string, state?: string, district?: string) {
    const query = new URLSearchParams({ crop });
    if (state) query.append('state', state);
    if (district) query.append('district', district);
    const res = await fetch(`${getBaseUrl()}/market/prices?${query.toString()}`);
    if (!res.ok) throw new Error('Market prices API failed');
    return res.json();
  },

  async calculateEconomics(payload: {
    crop?: string;
    farm_size_acres?: number;
    price_inr_per_quintal?: number;
    cultivation_cost_inr_per_acre?: number;
    yield_quintals_per_acre?: number;
    crops?: any[];
  }) {
    const res = await fetch(`${getBaseUrl()}/market/economics`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });
    if (!res.ok) throw new Error('Economics calculation API failed');
    return res.json();
  },

  async getPostHarvest(
    crop: string,
    farmSizeAcres?: number,
    harvestQuantityQuintals?: number,
    currentPrice?: number,
    farmerGoal?: string
  ) {
    const query = new URLSearchParams({ crop });
    if (farmSizeAcres) query.append('farm_size_acres', farmSizeAcres.toString());
    if (harvestQuantityQuintals) query.append('harvest_quantity_quintals', harvestQuantityQuintals.toString());
    if (currentPrice) query.append('current_price', currentPrice.toString());
    if (farmerGoal) query.append('farmer_goal', farmerGoal);
    const res = await fetch(`${getBaseUrl()}/market/post-harvest?${query.toString()}`);
    if (!res.ok) throw new Error('Post-harvest API failed');
    return res.json();
  },

  // Location APIs
  async resolveCoordinates(lat: number, lon: number) {
    const res = await fetch(`${getBaseUrl()}/location/resolve-coordinates`, {
      method: 'POST',
      headers: getHeaders(),
      body: JSON.stringify({ latitude: lat, longitude: lon })
    });
    if (!res.ok) throw new Error('Failed to resolve coordinates');
    return res.json();
  },

  async saveLocation(payload: {
    latitude?: number;
    longitude?: number;
    village?: string;
    mandal?: string;
    district?: string;
    state?: string;
    country?: string;
    source?: string;
    permission_status?: string;
  }) {
    const res = await fetch(`${getBaseUrl()}/location`, {
      method: 'POST',
      headers: getHeaders(),
      body: JSON.stringify(payload)
    });
    if (!res.ok) throw new Error('Failed to save location');
    return res.json();
  },

  async getLocation() {
    const res = await fetch(`${getBaseUrl()}/location`, {
      headers: getHeaders()
    });
    if (!res.ok) return null;
    const data = await res.json();
    return data.location;
  },

  async deleteLocation() {
    const res = await fetch(`${getBaseUrl()}/location`, {
      method: 'DELETE',
      headers: getHeaders()
    });
    return res.json();
  },

  // Conversation Management APIs
  async getConversations(limit: number = 50) {
    const res = await fetch(`${getBaseUrl()}/conversations?limit=${limit}`, {
      headers: getHeaders()
    });
    if (!res.ok) return [];
    const data = await res.json();
    return data.conversations || [];
  },

  async createConversation(title?: string, conversationId?: string) {
    const res = await fetch(`${getBaseUrl()}/conversations`, {
      method: 'POST',
      headers: getHeaders(),
      body: JSON.stringify({ title, conversation_id: conversationId })
    });
    return res.json();
  },

  async deleteConversation(conversationId: string) {
    const res = await fetch(`${getBaseUrl()}/conversations/${conversationId}`, {
      method: 'DELETE',
      headers: getHeaders()
    });
    return res.json();
  },

  async updateConversationTitle(conversationId: string, title: string) {
    const res = await fetch(`${getBaseUrl()}/conversations/${conversationId}`, {
      method: 'PATCH',
      headers: getHeaders(),
      body: JSON.stringify({ title })
    });
    return res.json();
  },

  async exportUserData() {
    const res = await fetch(`${getBaseUrl()}/conversations/export`, {
      headers: getHeaders()
    });
    return res.json();
  },

  // Memories Management APIs
  async getMemories(category?: string) {
    const query = category ? `?category=${category}` : '';
    const res = await fetch(`${getBaseUrl()}/memories${query}`, {
      headers: getHeaders()
    });
    if (!res.ok) return [];
    const data = await res.json();
    return data.memories || [];
  },

  async deleteMemory(memoryId: string) {
    const res = await fetch(`${getBaseUrl()}/memories/${memoryId}`, {
      method: 'DELETE',
      headers: getHeaders()
    });
    return res.json();
  },

  async clearAllMemories(category?: string) {
    const query = category ? `?category=${category}` : '';
    const res = await fetch(`${getBaseUrl()}/memories${query}`, {
      method: 'DELETE',
      headers: getHeaders()
    });
    return res.json();
  }
};

